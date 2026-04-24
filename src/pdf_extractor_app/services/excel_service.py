"""Excel export service."""

from __future__ import annotations

from typing import Any, Callable

from ..domain.constants import (
    BLANK_END_ROW,
    BLANK_START_ROW,
    EXCEL_SHEET_NAME_MAX_LENGTH,
    EXPECTED_POINT_COUNT,
    POINT_END_ROW,
    POINT_START_ROW,
)
from ..domain.models import ExtractionResult, WorkbookExportError

WorkbookLoader = Callable[..., Any]


class ExcelExportService:
    """Write parsed extraction results into an Excel workbook."""

    def __init__(self, workbook_loader: WorkbookLoader | None = None) -> None:
        self._workbook_loader = workbook_loader

    def export(
        self,
        *,
        template_workbook: str,
        output_workbook: str,
        extractions: list[ExtractionResult],
    ) -> None:
        """Export parsed results into a workbook copied from the first template sheet."""
        if not extractions:
            raise WorkbookExportError("error.no_successful_pdfs")

        workbook = self._load_workbook(template_workbook)
        try:
            if not workbook.worksheets:
                raise WorkbookExportError("error.template_no_worksheets")

            template_sheet = workbook.worksheets[0]
            pending_renames: list[tuple[Any, str]] = []
            for extraction in extractions:
                target_sheet = workbook.copy_worksheet(template_sheet)
                target_sheet.title = self._temporary_sheet_name(len(pending_renames) + 1)
                self._populate_sheet(target_sheet, extraction.values)
                pending_renames.append((target_sheet, extraction.sheet_name))

            workbook.remove(template_sheet)
            self._apply_final_sheet_names(workbook, pending_renames)
            workbook.save(output_workbook)
        except PermissionError as exc:
            raise WorkbookExportError(
                "error.output_save_failed",
                path=output_workbook,
            ) from exc
        except WorkbookExportError:
            raise
        except Exception as exc:
            raise WorkbookExportError("error.workbook_export_failed") from exc

    def _load_workbook(self, template_workbook: str) -> Any:
        if self._workbook_loader is not None:
            return self._workbook_loader(template_workbook)

        from openpyxl import load_workbook

        return load_workbook(template_workbook)

    def _populate_sheet(self, worksheet: Any, values: list[float]) -> None:
        if len(values) < EXPECTED_POINT_COUNT:
            raise WorkbookExportError(
                "error.not_enough_values",
                expected=EXPECTED_POINT_COUNT,
                found=len(values),
            )

        for row in range(BLANK_START_ROW, BLANK_END_ROW + 1):
            worksheet[f"E{row}"] = None

        for row in range(POINT_START_ROW, POINT_END_ROW + 1):
            worksheet[f"O{row}"] = None
            worksheet[f"P{row}"] = None

        for offset, value in enumerate(values[:EXPECTED_POINT_COUNT]):
            row = POINT_START_ROW + offset
            worksheet[f"O{row}"] = offset + 1
            worksheet[f"P{row}"] = value

    def _temporary_sheet_name(self, index: int) -> str:
        return f"_tmp_{index}"

    def _apply_final_sheet_names(
        self,
        workbook: Any,
        pending_renames: list[tuple[Any, str]],
    ) -> None:
        used_names = {sheet.title for sheet in workbook.worksheets}
        for sheet, desired_name in pending_renames:
            used_names.discard(sheet.title)
            final_name = self._make_unique_name(desired_name, used_names)
            sheet.title = final_name
            used_names.add(final_name)

    def _make_unique_name(self, desired_name: str, used_names: set[str]) -> str:
        if desired_name not in used_names:
            return desired_name

        counter = 2
        while True:
            suffix = f"_{counter}"
            trimmed = desired_name[: EXCEL_SHEET_NAME_MAX_LENGTH - len(suffix)]
            candidate = f"{trimmed}{suffix}"
            if candidate not in used_names:
                return candidate
            counter += 1
