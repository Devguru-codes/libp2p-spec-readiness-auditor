"""Markdown parsing helpers tailored to libp2p-style specs."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
LINK_RE = re.compile(r"!?\[[^\]]+\]\(([^)]+)\)")
TABLE_ROW_RE = re.compile(r"^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|")


@dataclass(frozen=True)
class Heading:
    level: int
    title: str
    line: int


@dataclass(frozen=True)
class MarkdownDocument:
    path: Path
    text: str
    headings: list[Heading]
    header_fields: dict[str, str]
    links: list[tuple[str, int]]

    @property
    def title(self) -> str | None:
        for heading in self.headings:
            if heading.level == 1:
                return heading.title
        return None

    def has_heading_matching(self, patterns: list[str]) -> bool:
        lowered = [heading.title.lower() for heading in self.headings]
        return any(any(pattern in title for pattern in patterns) for title in lowered)

    def first_heading_line_matching(self, patterns: list[str]) -> int | None:
        for heading in self.headings:
            title = heading.title.lower()
            if any(pattern in title for pattern in patterns):
                return heading.line
        return None


def parse_markdown(path: Path) -> MarkdownDocument:
    text = path.read_text(encoding="utf-8")
    headings: list[Heading] = []
    header_fields: dict[str, str] = {}
    links: list[tuple[str, int]] = []
    lines = text.splitlines()

    for index, line in enumerate(lines, start=1):
        heading = HEADING_RE.match(line)
        if heading:
            headings.append(
                Heading(
                    level=len(heading.group(1)),
                    title=heading.group(2).strip().strip("#").strip(),
                    line=index,
                )
            )

        table = TABLE_ROW_RE.match(line)
        if table:
            key = _normalize_key(table.group(1))
            value = table.group(2).strip()
            if key:
                header_fields[key] = value

        for match in LINK_RE.finditer(line):
            links.append((match.group(1), index))

    return MarkdownDocument(path=path, text=text, headings=headings, header_fields=header_fields, links=links)


def _normalize_key(value: str) -> str:
    cleaned = re.sub(r"[*`]", "", value).strip().lower()
    return re.sub(r"\s+", " ", cleaned)
