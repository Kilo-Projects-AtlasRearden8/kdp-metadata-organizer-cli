"""JSON-backed storage for series and book records."""

from __future__ import annotations

import json
import os
from typing import Dict, List, Optional

from .config import data_path
from .models import Book, Series


class Store:
    """Thread-unsafe JSON store for series and books."""

    def __init__(self, app_dir: str) -> None:
        self.app_dir = app_dir
        self.path = data_path(app_dir)
        self._series: Dict[str, Series] = {}
        self._books: Dict[str, Book] = {}
        self._loaded = False

    def _load(self) -> None:
        if self._loaded:
            return
        self._loaded = True
        if not os.path.exists(self.path):
            return
        try:
            with open(self.path, "r", encoding="utf-8") as handle:
                data = json.load(handle)
        except (json.JSONDecodeError, OSError):
            return
        if not isinstance(data, dict):
            return
        for entry in data.get("series", []):
            if isinstance(entry, dict):
                series = Series.from_dict(entry)
                self._series[series.name] = series
        for entry in data.get("books", []):
            if isinstance(entry, dict):
                book = Book.from_dict(entry)
                self._books[book.title] = book

    def _save(self) -> None:
        os.makedirs(self.app_dir, exist_ok=True)
        payload = {
            "series": [series.to_dict() for series in self._series.values()],
            "books": [book.to_dict() for book in self._books.values()],
        }
        with open(self.path, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2)

    def series_list(self) -> List[Series]:
        self._load()
        return sorted(self._series.values(), key=lambda s: s.name.lower())

    def series_get(self, name: str) -> Optional[Series]:
        self._load()
        return self._series.get(name)

    def series_add(self, series: Series) -> None:
        self._load()
        self._series[series.name] = series
        self._save()

    def series_remove(self, name: str) -> bool:
        self._load()
        if name not in self._series:
            return False
        del self._series[name]
        self._save()
        return True

    def book_list(self) -> List[Book]:
        self._load()
        return sorted(self._books.values(), key=lambda b: b.title.lower())

    def book_get(self, title: str) -> Optional[Book]:
        self._load()
        return self._books.get(title)

    def book_add(self, book: Book) -> None:
        self._load()
        self._books[book.title] = book
        self._save()

    def book_remove(self, title: str) -> bool:
        self._load()
        if title not in self._books:
            return False
        del self._books[title]
        self._save()
        return True
