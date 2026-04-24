from __future__ import annotations

import unittest

from pdf_extractor_app.domain.models import ExtractionResult, WorkbookExportError
from pdf_extractor_app.services.excel_service import ExcelExportService


class FakeWorksheet:
    def __init__(self, title: str) -> None:
        self.title = title
        self.cells: dict[str, object] = {}

    def __setitem__(self, key: str, value: object) -> None:
        self.cells[key] = value

    def __getitem__(self, key: str) -> object:
        return self.cells.get(key)


class FakeWorkbook:
    def __init__(self) -> None:
        self.template = FakeWorksheet("Template")
        self.worksheets = [self.template]
        self.saved_path: str | None = None

    def copy_worksheet(self, worksheet: FakeWorksheet) -> FakeWorksheet:
        copied = FakeWorksheet(worksheet.title)
        copied.cells.update(worksheet.cells)
        self.worksheets.append(copied)
        return copied

    def remove(self, worksheet: FakeWorksheet) -> None:
        self.worksheets.remove(worksheet)

    def save(self, output_path: str) -> None:
        self.saved_path = output_path


class EmptyWorkbook:
    def __init__(self) -> None:
        self.worksheets: list[FakeWorksheet] = []


class PermissionErrorWorkbook(FakeWorkbook):
    def save(self, output_path: str) -> None:
        raise PermissionError(output_path)


class ExcelExportServiceTests(unittest.TestCase):
    def test_exports_one_sheet_per_result_and_removes_template_sheet(self) -> None:
        workbook = FakeWorkbook()
        service = ExcelExportService(workbook_loader=lambda _: workbook)
        extraction_a = ExtractionResult(
            source_path="a.pdf",
            sheet_name="ReportA",
            values=[float(index) for index in range(1, 50)],
        )
        extraction_b = ExtractionResult(
            source_path="b.pdf",
            sheet_name="ReportB",
            values=[float(index) * 10 for index in range(1, 50)],
        )

        service.export(
            template_workbook="template.xlsx",
            output_workbook="output.xlsx",
            extractions=[extraction_a, extraction_b],
        )

        self.assertEqual(workbook.saved_path, "output.xlsx")
        self.assertEqual([sheet.title for sheet in workbook.worksheets], ["ReportA", "ReportB"])

        first_sheet = workbook.worksheets[0]
        self.assertIsNone(first_sheet.cells["E4"])
        self.assertIsNone(first_sheet.cells["E32"])
        self.assertEqual(first_sheet.cells["O4"], 1)
        self.assertEqual(first_sheet.cells["O52"], 49)
        self.assertEqual(first_sheet.cells["P4"], 1.0)
        self.assertEqual(first_sheet.cells["P52"], 49.0)

    def test_raises_when_no_extractions_are_provided(self) -> None:
        service = ExcelExportService(workbook_loader=lambda _: FakeWorkbook())

        with self.assertRaises(WorkbookExportError):
            service.export(
                template_workbook="template.xlsx",
                output_workbook="output.xlsx",
                extractions=[],
            )

    def test_renames_sheets_predictably_after_template_removal(self) -> None:
        workbook = FakeWorkbook()
        workbook.template.title = "Report"
        service = ExcelExportService(workbook_loader=lambda _: workbook)

        service.export(
            template_workbook="template.xlsx",
            output_workbook="output.xlsx",
            extractions=[
                ExtractionResult(
                    source_path="a.pdf",
                    sheet_name="Report",
                    values=[float(index) for index in range(1, 50)],
                )
            ],
        )

        self.assertEqual([sheet.title for sheet in workbook.worksheets], ["Report"])

    def test_clears_existing_output_cells_before_writing(self) -> None:
        workbook = FakeWorkbook()
        workbook.template.cells["E4"] = "should clear"
        workbook.template.cells["O4"] = "old point"
        workbook.template.cells["P4"] = "old value"
        service = ExcelExportService(workbook_loader=lambda _: workbook)

        service.export(
            template_workbook="template.xlsx",
            output_workbook="output.xlsx",
            extractions=[
                ExtractionResult(
                    source_path="a.pdf",
                    sheet_name="Report",
                    values=[float(index) for index in range(1, 50)],
                )
            ],
        )

        sheet = workbook.worksheets[0]
        self.assertIsNone(sheet.cells["E4"])
        self.assertEqual(sheet.cells["O4"], 1)
        self.assertEqual(sheet.cells["P4"], 1.0)

    def test_raises_when_template_has_no_worksheets(self) -> None:
        service = ExcelExportService(workbook_loader=lambda _: EmptyWorkbook())

        with self.assertRaises(WorkbookExportError):
            service.export(
                template_workbook="template.xlsx",
                output_workbook="output.xlsx",
                extractions=[
                    ExtractionResult(
                        source_path="a.pdf",
                        sheet_name="Report",
                        values=[float(index) for index in range(1, 50)],
                    )
                ],
            )

    def test_raises_when_output_workbook_cannot_be_saved(self) -> None:
        service = ExcelExportService(workbook_loader=lambda _: PermissionErrorWorkbook())

        with self.assertRaises(WorkbookExportError):
            service.export(
                template_workbook="template.xlsx",
                output_workbook="output.xlsx",
                extractions=[
                    ExtractionResult(
                        source_path="a.pdf",
                        sheet_name="Report",
                        values=[float(index) for index in range(1, 50)],
                    )
                ],
            )
