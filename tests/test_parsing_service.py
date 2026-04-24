from __future__ import annotations

import unittest

from pdf_extractor_app.domain.models import (
    DescriptionSectionNotFoundError,
    NotEnoughValuesError,
)
from pdf_extractor_app.services.parsing_service import DescriptionParsingService


class DescriptionParsingServiceTests(unittest.TestCase):
    def test_extracts_indexed_values_from_description_section(self) -> None:
        lines = "\n".join(f"{index} {index / 10:.1f}" for index in range(1, 50))
        raw_text = f"""
        15. Previous
        ignored
        16. Description
        {lines}
        17. Result
        999 999
        """

        result = DescriptionParsingService().parse_description(raw_text, "report.pdf")

        self.assertEqual(len(result.values), 49)
        self.assertEqual(result.values[0], 0.1)
        self.assertEqual(result.values[-1], 4.9)

    def test_truncates_to_first_49_plain_numeric_values(self) -> None:
        values = " ".join(str(index) for index in range(100, 155))
        raw_text = f"16. Description\n{values}\n17. Result"

        result = DescriptionParsingService().parse_description(raw_text, "report.pdf")

        self.assertEqual(len(result.values), 49)
        self.assertEqual(result.values[0], 100.0)
        self.assertEqual(result.values[-1], 148.0)

    def test_raises_when_section_is_missing(self) -> None:
        with self.assertRaises(DescriptionSectionNotFoundError):
            DescriptionParsingService().parse_description("15. Other", "report.pdf")

    def test_raises_when_fewer_than_49_values_are_found(self) -> None:
        raw_text = "16. Description\n1 2 3\n17. Result"

        with self.assertRaises(NotEnoughValuesError):
            DescriptionParsingService().parse_description(raw_text, "report.pdf")

    def test_indexed_lines_do_not_fall_back_to_misread_index_numbers(self) -> None:
        lines = "\n".join(f"{index} {index / 10:.1f}" for index in range(1, 10))
        raw_text = f"16. Description\n{lines}\n17. Result"

        with self.assertRaises(NotEnoughValuesError):
            DescriptionParsingService().parse_description(raw_text, "report.pdf")
