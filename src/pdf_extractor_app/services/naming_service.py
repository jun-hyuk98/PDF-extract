"""Worksheet naming rules for Excel-safe sheet names."""

from __future__ import annotations

import re

from ..domain.constants import EXCEL_SHEET_NAME_MAX_LENGTH

_INVALID_SHEET_CHARS = re.compile(r"[:\\/?*\[\]]")


class WorksheetNamingService:
    """Generate deterministic Excel-safe worksheet names."""

    def sanitize(self, proposed_name: str) -> str:
        """Return an Excel-safe base worksheet name."""
        cleaned = _INVALID_SHEET_CHARS.sub("_", proposed_name).strip().strip("'")
        cleaned = cleaned or "Sheet"
        return cleaned[:EXCEL_SHEET_NAME_MAX_LENGTH]

    def make_unique_sheet_name(self, *, proposed_name: str, used_names: set[str]) -> str:
        """Return a unique worksheet name within Excel limits."""
        base_name = self.sanitize(proposed_name)
        if base_name not in used_names:
            return base_name

        counter = 2
        while True:
            suffix = f"_{counter}"
            trimmed = base_name[: EXCEL_SHEET_NAME_MAX_LENGTH - len(suffix)]
            candidate = f"{trimmed}{suffix}"
            if candidate not in used_names:
                return candidate
            counter += 1

