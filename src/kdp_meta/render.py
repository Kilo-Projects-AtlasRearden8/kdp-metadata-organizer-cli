"""Rendering and submission of KDP metadata."""

from __future__ import annotations

import json
import sys
from typing import Any, Dict, List, Optional

from .config import Config
from .models import Book, Series
from .store import Store


def merge_metadata(book: Book, series: Optional[Series]) -> Dict[str, Any]:
    """Merge book metadata with series defaults.

    Book-specific values always win over series defaults.
    """
    categories: List[str] = []
    if series:
        categories.extend(series.categories)
    categories.extend(book.categories)
    # de-duplicate while preserving order
    seen = set()
    merged_categories = []
    for value in categories:
        if value and value not in seen:
            seen.add(value)
            merged_categories.append(value)

    keywords: List[str] = []
    if series:
        keywords.extend(series.keywords)
    keywords.extend(book.keywords)
    seen = set()
    merged_keywords = []
    for value in keywords:
        if value and value not in seen:
            seen.add(value)
            merged_keywords.append(value)

    series_name = book.series or (series.name if series else "")
    description = book.description or (series.description if series else "")

    return {
        "title": book.title,
        "series": series_name,
        "volume": book.volume,
        "categories": merged_categories,
        "keywords": merged_keywords,
        "description": description,
    }


def render_text(metadata: Dict[str, Any], dry_run: bool = True) -> str:
    """Format metadata as human-readable text."""
    lines: List[str] = []
    mode = "DRY-RUN (no changes will be sent)" if dry_run else "EXECUTE"
    lines.append(f"KDP metadata ({mode})")
    lines.append("=" * 40)
    lines.append(f"Title: {metadata.get('title', '')}")
    if metadata.get("series"):
        lines.append(f"Series: {metadata['series']}")
        if metadata.get("volume"):
            lines.append(f"Volume: {metadata['volume']}")
    if metadata.get("categories"):
        lines.append(f"Categories: {', '.join(metadata['categories'])}")
    if metadata.get("keywords"):
        lines.append(f"Keywords: {', '.join(metadata['keywords'])}")
    if metadata.get("description"):
        lines.append(f"Description: {metadata['description']}")
    lines.append("")
    if dry_run:
        lines.append("Safe-by-default: nothing was submitted. Re-run with --execute to send.")
    return "\n".join(lines)


def render_json(metadata: Dict[str, Any]) -> str:
    return json.dumps(metadata, indent=2)


def submit_metadata(endpoint: str, metadata: Dict[str, Any], timeout: int = 10) -> Dict[str, Any]:
    """POST metadata to the configured endpoint.

    Uses only the standard library. Returns the parsed response dict or an
    error dict when the request fails.
    """
    from urllib.error import HTTPError, URLError
    from urllib.request import Request, urlopen

    payload = json.dumps(metadata).encode("utf-8")
    request = Request(
        endpoint,
        data=payload,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            body = response.read().decode("utf-8")
            status = response.status
    except HTTPError as exc:
        body = exc.read().decode("utf-8") if exc.fp else ""
        status = exc.code
        return {"ok": False, "status": status, "body": body}
    except URLError as exc:
        return {"ok": False, "status": None, "body": str(exc)}
    except Exception as exc:  # pragma: no cover - network edge cases
        return {"ok": False, "status": None, "body": str(exc)}

    try:
        parsed = json.loads(body) if body else {}
    except json.JSONDecodeError:
        parsed = {"raw": body}
    return {"ok": True, "status": status, "body": parsed}


def run_render(
    store: Store,
    config: Config,
    title: Optional[str],
    execute: bool,
    endpoint_override: Optional[str],
    json_output: bool = False,
) -> int:
    """Render (and optionally submit) metadata for a book.

    Returns 0 on success, non-zero on failure.
    """
    books = store.book_list()
    if not books:
        print("No books found. Add one with: kdp-meta book add <title> --series <name>", file=sys.stderr)
        return 1

    if title is None:
        if len(books) == 1:
            book = books[0]
        else:
            print("Multiple books found. Specify one of:", file=sys.stderr)
            for book in books:
                print(f"  - {book.title}", file=sys.stderr)
            return 1
    else:
        book = store.book_get(title)
        if book is None:
            print(f"Book not found: {title}", file=sys.stderr)
            return 1

    series = store.series_get(book.series) if book.series else None
    metadata = merge_metadata(book, series)

    dry_run = config.dry_run and not execute
    endpoint = endpoint_override or config.endpoint

    if json_output:
        print(render_json(metadata))
    else:
        print(render_text(metadata, dry_run=dry_run))

    if not dry_run:
        if not endpoint:
            print("Error: no endpoint configured. Set one with --endpoint or 'kdp-meta config --endpoint <url>'.", file=sys.stderr)
            return 1
        result = submit_metadata(endpoint, metadata)
        if result["ok"]:
            print(f"\nSubmitted to {endpoint} (HTTP {result['status']})")
        else:
            status = result["status"]
            print(f"\nSubmission to {endpoint} failed (HTTP {status}): {result['body']}", file=sys.stderr)
            return 1
    return 0
