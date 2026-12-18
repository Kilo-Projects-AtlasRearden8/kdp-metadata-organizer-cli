"""Command-line interface for the KDP metadata organizer."""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from .config import Config, default_app_dir, load_config, save_config
from .models import Book, Series
from .render import merge_metadata, render_json, render_text, run_render, submit_metadata
from .store import Store


def _store_from_config(config: Config) -> Store:
    return Store(config.data_dir or default_app_dir())


def _split_csv(value: Optional[str]) -> List[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


def cmd_init(args: argparse.Namespace) -> int:
    app_dir = args.dir or default_app_dir()
    config = Config(data_dir=app_dir, dry_run=True)
    os_makedirs(app_dir)
    save_config(config)
    print(f"Initialized KDP metadata organizer at {app_dir}")
    print("Safe-by-default: dry-run is enabled. Use --execute to submit metadata.")
    return 0


def os_makedirs(path: str) -> None:
    import os

    os.makedirs(path, exist_ok=True)


def cmd_config(args: argparse.Namespace) -> int:
    app_dir = args.dir or default_app_dir()
    config = load_config(app_dir)
    changed = False
    if args.endpoint is not None:
        config.endpoint = args.endpoint
        changed = True
    if args.set_dry_run:
        config.dry_run = True
        changed = True
    if args.set_execute:
        config.dry_run = False
        changed = True
    if changed:
        save_config(config)
    print(f"Endpoint: {config.endpoint or '<none>'}")
    print(f"Dry-run: {config.dry_run}")
    print(f"Data dir: {config.data_dir or app_dir}")
    return 0


def cmd_series_add(args: argparse.Namespace) -> int:
    app_dir = args.dir or default_app_dir()
    store = Store(app_dir)
    series = Series(
        name=args.name,
        description=args.description or "",
        categories=_split_csv(args.categories),
        keywords=_split_csv(args.keywords),
    )
    store.series_add(series)
    print(f"Added series '{args.name}'")
    return 0


def cmd_series_list(args: argparse.Namespace) -> int:
    app_dir = args.dir or default_app_dir()
    store = Store(app_dir)
    series_list = store.series_list()
    if not series_list:
        print("No series found.")
        return 0
    for series in series_list:
        cats = ", ".join(series.categories) or "-"
        keys = ", ".join(series.keywords) or "-"
        print(f"{series.name} | categories: {cats} | keywords: {keys}")
    return 0


def cmd_series_remove(args: argparse.Namespace) -> int:
    app_dir = args.dir or default_app_dir()
    store = Store(app_dir)
    if store.series_remove(args.name):
        print(f"Removed series '{args.name}'")
        return 0
    print(f"Series not found: {args.name}", file=sys.stderr)
    return 1


def cmd_book_add(args: argparse.Namespace) -> int:
    app_dir = args.dir or default_app_dir()
    store = Store(app_dir)
    series = store.series_get(args.series)
    if series is None:
        print(f"Series not found: {args.series}. Create it first with 'kdp-meta series add <name>'.", file=sys.stderr)
        return 1
    categories = _split_csv(args.categories) if args.categories else list(series.categories)
    keywords = _split_csv(args.keywords) if args.keywords else list(series.keywords)
    book = Book(
        title=args.title,
        series=args.series,
        volume=args.volume,
        categories=categories,
        keywords=keywords,
        description=args.description or series.description,
    )
    store.book_add(book)
    print(f"Added book '{args.title}' to series '{args.series}'")
    return 0


def cmd_book_list(args: argparse.Namespace) -> int:
    app_dir = args.dir or default_app_dir()
    store = Store(app_dir)
    books = store.book_list()
    if not books:
        print("No books found.")
        return 0
    for book in books:
        series_info = f"series: {book.series}" + (f" (vol. {book.volume})" if book.volume else "")
        print(f"{book.title} | {series_info}")
    return 0


def cmd_book_remove(args: argparse.Namespace) -> int:
    app_dir = args.dir or default_app_dir()
    store = Store(app_dir)
    if store.book_remove(args.title):
        print(f"Removed book '{args.title}'")
        return 0
    print(f"Book not found: {args.title}", file=sys.stderr)
    return 1


def cmd_render(args: argparse.Namespace) -> int:
    app_dir = args.dir or default_app_dir()
    config = load_config(app_dir)
    store = Store(config.data_dir or app_dir)
    return run_render(
        store=store,
        config=config,
        title=args.title,
        execute=args.execute,
        endpoint_override=args.endpoint,
        json_output=args.json,
    )


def cmd_submit(args: argparse.Namespace) -> int:
    """Submit metadata to an endpoint (requires --execute)."""
    app_dir = args.dir or default_app_dir()
    config = load_config(app_dir)
    store = Store(config.data_dir or app_dir)

    books = store.book_list()
    if not books:
        print("No books found.", file=sys.stderr)
        return 1
    if args.title:
        book = store.book_get(args.title)
        if book is None:
            print(f"Book not found: {args.title}", file=sys.stderr)
            return 1
    elif len(books) == 1:
        book = books[0]
    else:
        print("Multiple books found. Specify one of:", file=sys.stderr)
        for book in books:
            print(f"  - {book.title}", file=sys.stderr)
        return 1

    series = store.series_get(book.series) if book.series else None
    metadata = merge_metadata(book, series)

    endpoint = args.endpoint or config.endpoint
    if not endpoint:
        print("Error: no endpoint configured.", file=sys.stderr)
        return 1

    if not args.execute:
        print("Refusing to submit without --execute. Dry-run preview:")
        print(render_text(metadata, dry_run=True))
        print("Re-run with --execute to submit.")
        return 1

    result = submit_metadata(endpoint, metadata)
    if result["ok"]:
        print(f"Submitted '{book.title}' to {endpoint} (HTTP {result['status']})")
        return 0
    print(f"Submission failed (HTTP {result['status']}): {result['body']}", file=sys.stderr)
    return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="kdp-meta",
        description="Organize KDP book metadata (series, categories, keywords) with safe-by-default dry-run mode.",
    )
    parser.add_argument("--version", action="version", version="kdp-meta 0.1.0")
    parser.add_argument("--dir", help="Application data directory (default: ~/.kdp-meta)")

    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize the data directory and config.")
    p_init.add_argument("--dir", help="Data directory to initialize")
    p_init.set_defaults(func=cmd_init)

    p_config = sub.add_parser("config", help="Show or update configuration.")
    p_config.add_argument("--endpoint", help="Set the KDP endpoint URL")
    p_config.add_argument("--dry-run", dest="set_dry_run", action="store_true", help="Enable safe dry-run mode")
    p_config.add_argument("--execute", dest="set_execute", action="store_true", help="Disable dry-run (allow submissions)")
    p_config.set_defaults(func=cmd_config)

    p_series_add = sub.add_parser("series-add", help="Add a series with reusable categories and keywords.")
    p_series_add.add_argument("name", help="Series name")
    p_series_add.add_argument("--categories", help="Comma-separated categories")
    p_series_add.add_argument("--keywords", help="Comma-separated keywords")
    p_series_add.add_argument("--description", help="Series description")
    p_series_add.set_defaults(func=cmd_series_add)

    p_series_list = sub.add_parser("series-list", help="List all series.")
    p_series_list.set_defaults(func=cmd_series_list)

    p_series_remove = sub.add_parser("series-remove", help="Remove a series.")
    p_series_remove.add_argument("name", help="Series name")
    p_series_remove.set_defaults(func=cmd_series_remove)

    p_book_add = sub.add_parser("book-add", help="Add a book to a series.")
    p_book_add.add_argument("title", help="Book title")
    p_book_add.add_argument("--series", required=True, help="Series name")
    p_book_add.add_argument("--volume", type=int, default=0, help="Volume number")
    p_book_add.add_argument("--categories", help="Comma-separated categories (overrides series defaults)")
    p_book_add.add_argument("--keywords", help="Comma-separated keywords (overrides series defaults)")
    p_book_add.add_argument("--description", help="Book description")
    p_book_add.set_defaults(func=cmd_book_add)

    p_book_list = sub.add_parser("book-list", help="List all books.")
    p_book_list.set_defaults(func=cmd_book_list)

    p_book_remove = sub.add_parser("book-remove", help="Remove a book.")
    p_book_remove.add_argument("title", help="Book title")
    p_book_remove.set_defaults(func=cmd_book_remove)

    p_render = sub.add_parser("render", help="Render KDP-ready metadata (dry-run by default).")
    p_render.add_argument("title", nargs="?", help="Book title (optional if only one book exists)")
    p_render.add_argument("--execute", action="store_true", help="Actually submit instead of dry-run")
    p_render.add_argument("--endpoint", help="Override the configured endpoint")
    p_render.add_argument("--json", action="store_true", help="Output JSON instead of text")
    p_render.set_defaults(func=cmd_render)

    p_submit = sub.add_parser("submit", help="Submit metadata to an endpoint (requires --execute).")
    p_submit.add_argument("title", nargs="?", help="Book title")
    p_submit.add_argument("--endpoint", help="Override the configured endpoint")
    p_submit.add_argument("--execute", action="store_true", help="Required to actually submit")
    p_submit.set_defaults(func=cmd_submit)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    func = getattr(args, "func", None)
    if func is None:
        parser.print_help(sys.stderr)
        return 1
    return func(args)


if __name__ == "__main__":
    sys.exit(main())
