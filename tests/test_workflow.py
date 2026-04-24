from __future__ import annotations

import unittest
from unittest.mock import Mock, patch

from pdf_extractor_app.application.workflow import WorkflowCoordinator
from pdf_extractor_app.domain.models import (
    AppInputs,
    DescriptionSectionNotFoundError,
    ExtractionResult,
    NotEnoughValuesError,
    PdfWorkItem,
    WorkbookExportError,
)
from pdf_extractor_app.services.i18n_service import LocalizationService


class WorkflowCoordinatorTests(unittest.TestCase):
    def test_exports_successful_pdfs_and_reports_failures(self) -> None:
        localizer = LocalizationService(default_language="en")
        discovery = Mock()
        discovery.discover.return_value = [
            PdfWorkItem(path="a.pdf", file_name="a.pdf", stem="a"),
            PdfWorkItem(path="b.pdf", file_name="b.pdf", stem="b"),
        ]
        text_extraction = Mock()
        text_extraction.extract_text.side_effect = ["text-a", "text-b"]
        parsing = Mock()
        parsing.parse_description.side_effect = [
            ExtractionResult(source_path="a.pdf", values=[float(i) for i in range(1, 50)]),
            NotEnoughValuesError(expected=49, found=10),
        ]
        naming = Mock()
        naming.make_unique_sheet_name.side_effect = ["SheetA"]
        excel = Mock()
        workflow = WorkflowCoordinator(
            localizer=localizer,
            discovery_service=discovery,
            text_extraction_service=text_extraction,
            parsing_service=parsing,
            naming_service=naming,
            excel_service=excel,
        )

        log_messages: list[str] = []
        with patch("pdf_extractor_app.application.workflow.validate_inputs", return_value=[]):
            result = workflow.run(
                AppInputs(
                    pdf_folder="pdfs",
                    template_workbook="template.xlsx",
                    output_workbook="output.xlsx",
                    language="en",
                ),
                log_handler=log_messages.append,
            )

        self.assertTrue(result.success)
        self.assertEqual(result.summary.success_count, 1)
        self.assertEqual(result.summary.failure_count, 1)
        self.assertEqual(result.summary.failed_files, ["b.pdf"])
        excel.export.assert_called_once()
        export_extractions = excel.export.call_args.kwargs["extractions"]
        self.assertEqual(len(export_extractions), 1)
        self.assertEqual(export_extractions[0].sheet_name, "SheetA")
        self.assertTrue(any("Failed to process b.pdf" in message for message in log_messages))

    def test_returns_failure_when_no_pdf_succeeds(self) -> None:
        localizer = LocalizationService(default_language="en")
        discovery = Mock()
        discovery.discover.return_value = [
            PdfWorkItem(path="a.pdf", file_name="a.pdf", stem="a"),
        ]
        text_extraction = Mock()
        text_extraction.extract_text.return_value = "text-a"
        parsing = Mock()
        parsing.parse_description.side_effect = NotEnoughValuesError(expected=49, found=10)
        naming = Mock()
        excel = Mock()
        workflow = WorkflowCoordinator(
            localizer=localizer,
            discovery_service=discovery,
            text_extraction_service=text_extraction,
            parsing_service=parsing,
            naming_service=naming,
            excel_service=excel,
        )

        with patch("pdf_extractor_app.application.workflow.validate_inputs", return_value=[]):
            result = workflow.run(
                AppInputs(
                    pdf_folder="pdfs",
                    template_workbook="template.xlsx",
                    output_workbook="output.xlsx",
                    language="en",
                )
            )

        self.assertFalse(result.success)
        self.assertEqual(result.summary.success_count, 0)
        self.assertEqual(result.summary.failure_count, 1)
        self.assertEqual(
            result.message,
            "No PDFs were processed successfully, so no workbook was created.",
        )
        excel.export.assert_not_called()

    def test_returns_failure_when_export_fails(self) -> None:
        localizer = LocalizationService(default_language="en")
        discovery = Mock()
        discovery.discover.return_value = [
            PdfWorkItem(path="a.pdf", file_name="a.pdf", stem="a"),
        ]
        text_extraction = Mock()
        text_extraction.extract_text.return_value = "text-a"
        parsing = Mock()
        parsing.parse_description.return_value = ExtractionResult(
            source_path="a.pdf",
            values=[float(i) for i in range(1, 50)],
        )
        naming = Mock()
        naming.make_unique_sheet_name.return_value = "SheetA"
        excel = Mock()
        excel.export.side_effect = WorkbookExportError(
            "error.output_save_failed",
            path="output.xlsx",
        )
        workflow = WorkflowCoordinator(
            localizer=localizer,
            discovery_service=discovery,
            text_extraction_service=text_extraction,
            parsing_service=parsing,
            naming_service=naming,
            excel_service=excel,
        )

        with patch("pdf_extractor_app.application.workflow.validate_inputs", return_value=[]):
            result = workflow.run(
                AppInputs(
                    pdf_folder="pdfs",
                    template_workbook="template.xlsx",
                    output_workbook="output.xlsx",
                    language="en",
                )
            )

        self.assertFalse(result.success)
        self.assertEqual(
            result.message,
            "The output workbook could not be saved: output.xlsx",
        )

    def test_localizes_processing_failure_messages(self) -> None:
        localizer = LocalizationService(default_language="ko")
        discovery = Mock()
        discovery.discover.return_value = [
            PdfWorkItem(path="a.pdf", file_name="a.pdf", stem="a"),
        ]
        text_extraction = Mock()
        text_extraction.extract_text.return_value = "text-a"
        parsing = Mock()
        parsing.parse_description.side_effect = DescriptionSectionNotFoundError()
        naming = Mock()
        excel = Mock()
        workflow = WorkflowCoordinator(
            localizer=localizer,
            discovery_service=discovery,
            text_extraction_service=text_extraction,
            parsing_service=parsing,
            naming_service=naming,
            excel_service=excel,
        )

        logs: list[str] = []
        with patch("pdf_extractor_app.application.workflow.validate_inputs", return_value=[]):
            result = workflow.run(
                AppInputs(
                    pdf_folder="pdfs",
                    template_workbook="template.xlsx",
                    output_workbook="output.xlsx",
                    language="ko",
                ),
                log_handler=logs.append,
            )

        self.assertFalse(result.success)
        self.assertTrue(any("16. Description" in log for log in logs))
        self.assertEqual(
            result.summary.failures[0].message,
            "\"16. Description\" 구역을 찾지 못했습니다.",
        )
