from __future__ import annotations

import unittest
from unittest.mock import Mock, patch

from pdf_extractor_app.application.validation import validate_inputs
from pdf_extractor_app.domain.models import AppInputs


class ValidationTests(unittest.TestCase):
    def test_valid_inputs_have_no_issues(self) -> None:
        with patch("pdf_extractor_app.application.validation.Path") as path_cls:
            pdf_folder = Mock()
            template = Mock()
            output = Mock()
            path_cls.side_effect = [pdf_folder, template, output]

            pdf_folder.exists.return_value = True
            pdf_folder.is_dir.return_value = True

            template.exists.return_value = True
            template.is_file.return_value = True

            output.name = "output.xlsx"
            output.suffix.lower.return_value = ".xlsx"
            output_parent = output.parent
            output_parent.exists.return_value = True

            issues = validate_inputs(
                AppInputs(
                    pdf_folder="C:/reports",
                    template_workbook="C:/template.xlsx",
                    output_workbook="C:/output.xlsx",
                    language="en",
                )
            )

        self.assertEqual(issues, [])

    def test_invalid_inputs_are_reported(self) -> None:
        issues = validate_inputs(
            AppInputs(
                pdf_folder="missing-folder",
                template_workbook="missing-template.xlsx",
                output_workbook="missing-folder/output.txt",
                language="en",
            )
        )

        codes = {issue.code for issue in issues}
        self.assertIn("pdf_folder_missing", codes)
        self.assertIn("template_missing", codes)
        self.assertIn("output_extension_invalid", codes)
        self.assertIn("output_parent_missing", codes)
