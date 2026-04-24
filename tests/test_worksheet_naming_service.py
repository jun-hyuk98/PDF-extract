from __future__ import annotations

import unittest

from pdf_extractor_app.services.naming_service import WorksheetNamingService


class WorksheetNamingServiceTests(unittest.TestCase):
    def test_sanitizes_invalid_excel_characters(self) -> None:
        service = WorksheetNamingService()

        result = service.sanitize("bad:/name?*[]")

        self.assertEqual(result, "bad__name____")

    def test_makes_name_unique(self) -> None:
        service = WorksheetNamingService()

        name = service.make_unique_sheet_name(
            proposed_name="Report",
            used_names={"Report"},
        )

        self.assertEqual(name, "Report_2")
