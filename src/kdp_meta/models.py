"""Data models for KDP book metadata."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class Series:
    """A book series with reusable categories and keywords."""

    name: str
    description: str = ""
    categories: List[str] = field(default_factory=list)
    keywords: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "categories": list(self.categories),
            "keywords": list(self.keywords),
        }

    @staticmethod
    def from_dict(data: dict) -> "Series":
        return Series(
            name=data.get("name", ""),
            description=data.get("description", ""),
            categories=list(data.get("categories", [])),
            keywords=list(data.get("keywords", [])),
        )


@dataclass
class Book:
    """A single book with its KDP metadata."""

    title: str
    series: str = ""
    volume: int = 0
    categories: List[str] = field(default_factory=list)
    keywords: List[str] = field(default_factory=list)
    description: str = ""

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "series": self.series,
            "volume": self.volume,
            "categories": list(self.categories),
            "keywords": list(self.keywords),
            "description": self.description,
        }

    @staticmethod
    def from_dict(data: dict) -> "Book":
        return Book(
            title=data.get("title", ""),
            series=data.get("series", ""),
            volume=int(data.get("volume", 0) or 0),
            categories=list(data.get("categories", [])),
            keywords=list(data.get("keywords", [])),
            description=data.get("description", ""),
        )
