"""Parsing service for the 16. Description section."""

from __future__ import annotations

import re

from ..domain.constants import EXPECTED_POINT_COUNT
from ..domain.models import (
    DescriptionSectionNotFoundError,
    ExtractionResult,
    NotEnoughValuesError,
)

_DESCRIPTION_HEADER = re.compile(r"16\.\s*Description\b", re.IGNORECASE)
_NEXT_SECTION = re.compile(r"^\s*(?:1[7-9]|[2-9]\d)\.\s+\S", re.MULTILINE)
_NUMBER_PATTERN = re.compile(r"(?<![\w.])[-+]?\d+(?:\.\d+)?(?![\w.])")
_INDEXED_LINE_PATTERN = re.compile(
    r"^\s*(?P<index>\d{1,2})\s*[:.)-]?\s+(?P<value>[-+]?\d+(?:\.\d+)?)\s*$"
)


class DescriptionParsingService:
    """Parse extracted PDF text into the 49 expected values."""

    def parse_description(self, raw_text: str, source_path: str) -> ExtractionResult:
        """Parse the 16. Description section into the first 49 numeric values."""
        section_text = self._extract_description_section(raw_text)
        values = self._extract_values(section_text)
        if len(values) < EXPECTED_POINT_COUNT:
            raise NotEnoughValuesError(expected=EXPECTED_POINT_COUNT, found=len(values))

        return ExtractionResult(
            source_path=source_path,
            values=values[:EXPECTED_POINT_COUNT],
            section_text=section_text,
        )

    def _extract_description_section(self, raw_text: str) -> str:
        match = _DESCRIPTION_HEADER.search(raw_text)
        if match is None:
            raise DescriptionSectionNotFoundError()

        section_start = match.end()
        remaining = raw_text[section_start:]
        next_section_match = _NEXT_SECTION.search(remaining)
        if next_section_match is None:
            section_text = remaining
        else:
            section_text = remaining[: next_section_match.start()]

        cleaned = section_text.strip()
        if not cleaned:
            raise DescriptionSectionNotFoundError()
        return cleaned

    def _extract_values(self, section_text: str) -> list[float]:
        indexed_values = self._extract_indexed_line_values(section_text)
        if indexed_values:
            return indexed_values

        return [float(match.group(0)) for match in _NUMBER_PATTERN.finditer(section_text)]

    def _extract_indexed_line_values(self, section_text: str) -> list[float]:
        indexed: dict[int, float] = {}
        indexed_lines_found = False
        for raw_line in section_text.splitlines():
            line = " ".join(raw_line.split())
            match = _INDEXED_LINE_PATTERN.match(line)
            if match is None:
                continue

            indexed_lines_found = True
            index = int(match.group("index"))
            if not 1 <= index <= EXPECTED_POINT_COUNT:
                continue

            indexed[index] = float(match.group("value"))

        if not indexed_lines_found:
            return []

        ordered_indexes = list(range(1, EXPECTED_POINT_COUNT + 1))
        if not all(index in indexed for index in ordered_indexes):
            raise NotEnoughValuesError(expected=EXPECTED_POINT_COUNT, found=len(indexed))

        return [indexed[index] for index in ordered_indexes]
