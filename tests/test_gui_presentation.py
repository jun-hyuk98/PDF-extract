from __future__ import annotations

import unittest

from pdf_extractor_app.domain.models import AppInputs
from pdf_extractor_app.gui.presentation import (
    build_language_options,
    build_summary_text,
    has_required_inputs,
)
from pdf_extractor_app.services.i18n_service import LocalizationService


class GuiPresentationTests(unittest.TestCase):
    def test_build_language_options_uses_localized_labels(self) -> None:
        localizer = LocalizationService(default_language="en")

        options = build_language_options(localizer)

        self.assertEqual(
            [(option.code, option.label) for option in options],
            [("ko", "한국어"), ("en", "English")],
        )

    def test_has_required_inputs_returns_true_only_when_all_paths_exist_as_strings(self) -> None:
        complete = AppInputs(
            pdf_folder="pdfs",
            template_workbook="template.xlsx",
            output_workbook="output.xlsx",
            language="en",
        )
        missing = AppInputs(
            pdf_folder="pdfs",
            template_workbook="",
            output_workbook="output.xlsx",
            language="en",
        )

        self.assertTrue(has_required_inputs(complete))
        self.assertFalse(has_required_inputs(missing))

    def test_build_summary_text_reflects_input_completeness(self) -> None:
        localizer = LocalizationService(default_language="en")
        complete = AppInputs(
            pdf_folder="pdfs",
            template_workbook="template.xlsx",
            output_workbook="output.xlsx",
            language="en",
        )
        missing = AppInputs(
            pdf_folder="",
            template_workbook="template.xlsx",
            output_workbook="output.xlsx",
            language="en",
        )

        self.assertEqual(
            build_summary_text(localizer, complete),
            "You can run the export after confirming the inputs.",
        )
        self.assertEqual(
            build_summary_text(localizer, missing),
            "Select the PDF folder, template workbook, and output workbook path before running.",
        )
