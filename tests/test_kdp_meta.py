"""Tests for the KDP metadata organizer."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from unittest.mock import patch

from kdp_meta.cli import main
from kdp_meta.config import Config, default_app_dir, load_config, save_config
from kdp_meta.models import Book, Series
from kdp_meta.render import merge_metadata, render_text, submit_metadata
from kdp_meta.store import Store


class SeriesModelTests(unittest.TestCase):
    def test_round_trip(self) -> None:
        series = Series(
            name="The Massive AI Manual",
            description="Beginner AI guide",
            categories=["Computers & Technology", "Artificial Intelligence"],
            keywords=["AI", "beginners", "machine learning"],
        )
        data = series.to_dict()
        restored = Series.from_dict(data)
        self.assertEqual(restored.name, series.name)
        self.assertEqual(restored.categories, series.categories)
        self.assertEqual(restored.keywords, series.keywords)

    def test_defaults(self) -> None:
        series = Series(name="Solo")
        self.assertEqual(series.description, "")
        self.assertEqual(series.categories, [])
        self.assertEqual(series.keywords, [])


class BookModelTests(unittest.TestCase):
    def test_round_trip(self) -> None:
        book = Book(
            title="The Massive AI Manual vol. 2",
            series="The Massive AI Manual",
            volume=2,
            categories=["Computers & Technology"],
            keywords=["AI"],
            description="Volume two.",
        )
        restored = Book.from_dict(book.to_dict())
        self.assertEqual(restored.title, book.title)
        self.assertEqual(restored.volume, book.volume)

    def test_default_volume_zero(self) -> None:
        book = Book(title="Standalone")
        self.assertEqual(book.volume, 0)


class ConfigTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.mkdtemp()

    def test_missing_config_returns_defaults(self) -> None:
        config = load_config(self.tmpdir)
        self.assertTrue(config.dry_run)
        self.assertIsNone(config.endpoint)

    def test_save_and_load(self) -> None:
        config = Config(endpoint="https://example.com/kdp", dry_run=False, data_dir=self.tmpdir)
        save_config(config)
        loaded = load_config(self.tmpdir)
        self.assertEqual(loaded.endpoint, "https://example.com/kdp")
        self.assertFalse(loaded.dry_run)


class StoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.mkdtemp()
        self.store = Store(self.tmpdir)

    def test_series_crud(self) -> None:
        self.store.series_add(Series(name="S1", categories=["Cat"], keywords=["K1"]))
        self.assertEqual(len(self.store.series_list()), 1)
        got = self.store.series_get("S1")
        self.assertIsNotNone(got)
        self.assertEqual(got.categories, ["Cat"])
        self.assertTrue(self.store.series_remove("S1"))
        self.assertFalse(self.store.series_remove("S1"))
        self.assertEqual(len(self.store.series_list()), 0)

    def test_book_crud(self) -> None:
        self.store.book_add(Book(title="Book One", series="S1", volume=1))
        self.assertEqual(len(self.store.book_list()), 1)
        got = self.store.book_get("Book One")
        self.assertIsNotNone(got)
        self.assertEqual(got.volume, 1)
        self.assertTrue(self.store.book_remove("Book One"))
        self.assertEqual(len(self.store.book_list()), 0)

    def test_persistence(self) -> None:
        self.store.series_add(Series(name="Persisted"))
        new_store = Store(self.tmpdir)
        self.assertEqual(len(new_store.series_list()), 1)


class RenderTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.mkdtemp()
        self.store = Store(self.tmpdir)

    def test_merge_with_series_defaults(self) -> None:
        self.store.series_add(Series(
            name="S1",
            categories=["Cat A"],
            keywords=["K1"],
            description="series desc",
        ))
        self.store.book_add(Book(title="B1", series="S1", volume=1, keywords=["K2"]))
        book = self.store.book_get("B1")
        series = self.store.series_get("S1")
        metadata = merge_metadata(book, series)
        self.assertEqual(metadata["title"], "B1")
        self.assertEqual(metadata["series"], "S1")
        self.assertEqual(metadata["volume"], 1)
        self.assertIn("Cat A", metadata["categories"])
        self.assertEqual(metadata["keywords"], ["K1", "K2"])
        self.assertEqual(metadata["description"], "series desc")

    def test_merge_book_overrides_series(self) -> None:
        self.store.series_add(Series(name="S2", categories=["Cat A"]))
        self.store.book_add(Book(title="B2", series="S2", categories=["Cat B"]))
        book = self.store.book_get("B2")
        series = self.store.series_get("S2")
        metadata = merge_metadata(book, series)
        self.assertEqual(metadata["categories"], ["Cat A", "Cat B"])

    def test_render_text_dry_run(self) -> None:
        metadata = {
            "title": "B1",
            "series": "S1",
            "volume": 1,
            "categories": ["Cat A"],
            "keywords": ["K1"],
            "description": "desc",
        }
        text = render_text(metadata, dry_run=True)
        self.assertIn("DRY-RUN", text)
        self.assertIn("B1", text)
        self.assertIn("K1", text)

    def test_render_text_execute(self) -> None:
        metadata = {"title": "B1", "categories": [], "keywords": []}
        text = render_text(metadata, dry_run=False)
        self.assertIn("EXECUTE", text)
        self.assertNotIn("Safe-by-default", text)


class SubmitMetadataTests(unittest.TestCase):
    @patch("urllib.request.urlopen")
    def test_submit_success(self, mock_urlopen) -> None:
        mock_response = mock_urlopen.return_value.__enter__.return_value
        mock_response.status = 200
        mock_response.read.return_value = b'{"ok": true}'

        result = submit_metadata("https://example.com/kdp", {"title": "B1"})
        self.assertTrue(result["ok"])
        self.assertEqual(result["status"], 200)
        mock_urlopen.assert_called_once()
        request = mock_urlopen.call_args[0][0]
        self.assertEqual(request.method, "POST")
        self.assertIsNotNone(request.data)

    @patch("urllib.request.urlopen")
    def test_submit_http_error(self, mock_urlopen) -> None:
        from urllib.error import HTTPError

        class FakeFP:
            def read(self):
                return b"bad request"

            def close(self):
                return None

        mock_urlopen.side_effect = HTTPError("https://example.com/kdp", 400, "Bad Request", {}, FakeFP())
        result = submit_metadata("https://example.com/kdp", {"title": "B1"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], 400)


class CLIIntegrationTests(unittest.TestCase):
    """End-to-end tests exercising the `kdp-meta` CLI entry point."""

    def setUp(self) -> None:
        self.tmpdir = tempfile.mkdtemp()

    def run_cli(self, *args: str) -> int:
        return main(["--dir", self.tmpdir, *args])

    def test_init_creates_config(self) -> None:
        self.assertEqual(self.run_cli("init"), 0)
        config = load_config(self.tmpdir)
        self.assertTrue(config.dry_run)
        self.assertIsNone(config.endpoint)

    def test_series_and_book_crud(self) -> None:
        self.run_cli("init")
        self.assertEqual(
            self.run_cli(
                "series-add",
                "The Massive AI Manual",
                "--categories",
                "Computers & Technology,Artificial Intelligence",
                "--keywords",
                "AI,beginners",
                "--description",
                "Plain-English AI guides",
            ),
            0,
        )
        self.assertEqual(
            self.run_cli(
                "book-add",
                "The Massive AI Manual vol. 2",
                "--series",
                "The Massive AI Manual",
                "--volume",
                "2",
            ),
            0,
        )
        self.run_cli("book-list")

    def test_render_requires_book(self) -> None:
        self.run_cli("init")
        self.assertNotEqual(self.run_cli("render"), 0)

    def test_render_dry_run_by_default(self) -> None:
        self.run_cli("init")
        self.run_cli(
            "series-add",
            "S1",
            "--categories",
            "Cat A",
            "--keywords",
            "K1",
        )
        self.run_cli("book-add", "B1", "--series", "S1")
        code = self.run_cli("render", "B1")
        self.assertEqual(code, 0)

    def test_config_endpoint(self) -> None:
        self.run_cli("init")
        self.assertEqual(
            self.run_cli("config", "--endpoint", "https://example.com/kdp"),
            0,
        )
        config = load_config(self.tmpdir)
        self.assertEqual(config.endpoint, "https://example.com/kdp")
        self.assertTrue(config.dry_run)


if __name__ == "__main__":
    unittest.main()
