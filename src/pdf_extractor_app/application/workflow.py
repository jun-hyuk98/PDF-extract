"""Workflow orchestration for the PDF to Excel desktop app."""

from __future__ import annotations

from .log_dispatch import LogHandler, emit
from .validation import validate_inputs
from ..domain.models import (
    AppInputs,
    ExtractionResult,
    ProcessingFailure,
    ProcessingSummary,
    ValidationIssue,
    WorkflowError,
    WorkflowResult,
)
from ..services.excel_service import ExcelExportService
from ..services.i18n_service import LocalizationService
from ..services.naming_service import WorksheetNamingService
from ..services.parsing_service import DescriptionParsingService
from ..services.pdf_discovery_service import PdfDiscoveryService
from ..services.pdf_text_extraction_service import PdfTextExtractionService


class WorkflowCoordinator:
    """Coordinate the user-driven batch workflow."""

    def __init__(
        self,
        *,
        localizer: LocalizationService,
        discovery_service: PdfDiscoveryService,
        text_extraction_service: PdfTextExtractionService,
        parsing_service: DescriptionParsingService,
        naming_service: WorksheetNamingService,
        excel_service: ExcelExportService,
    ) -> None:
        self._localizer = localizer
        self._discovery_service = discovery_service
        self._text_extraction_service = text_extraction_service
        self._parsing_service = parsing_service
        self._naming_service = naming_service
        self._excel_service = excel_service

    def run(self, inputs: AppInputs, log_handler: LogHandler | None = None) -> WorkflowResult:
        """Run the batch workflow and return a high-level result."""
        self._localizer.set_language(inputs.language)
        issues = validate_inputs(inputs)
        if issues:
            emit(log_handler, self._localizer.translate("log.validation_failed"))
            return WorkflowResult(
                success=False,
                summary=ProcessingSummary(
                    processed_count=0,
                    success_count=0,
                    failure_count=0,
                    skipped_count=0,
                    output_path=inputs.output_workbook,
                ),
                validation_issues=issues,
                message=self._format_validation_message(issues),
            )

        emit(log_handler, self._localizer.translate("log.start"))
        emit(log_handler, self._localizer.translate("log.scan_folder"))

        work_items = self._discovery_service.discover(inputs.pdf_folder)
        if not work_items:
            message = self._localizer.translate("error.no_pdfs")
            emit(log_handler, message)
            return WorkflowResult(
                success=False,
                summary=ProcessingSummary(
                    processed_count=0,
                    success_count=0,
                    failure_count=0,
                    skipped_count=0,
                    output_path=inputs.output_workbook,
                ),
                message=message,
            )

        emit(
            log_handler,
            self._localizer.translate("log.pdfs_found", count=len(work_items)),
        )

        extraction_results: list[ExtractionResult] = []
        failures: list[ProcessingFailure] = []
        used_sheet_names: set[str] = set()

        for work_item in work_items:
            emit(
                log_handler,
                self._localizer.translate("log.processing_pdf", name=work_item.file_name),
            )
            try:
                raw_text = self._text_extraction_service.extract_text(work_item.path)
                result = self._parsing_service.parse_description(raw_text, work_item.path)
                result.sheet_name = self._naming_service.make_unique_sheet_name(
                    proposed_name=work_item.stem,
                    used_names=used_sheet_names,
                )
                used_sheet_names.add(result.sheet_name)
                extraction_results.append(result)
                emit(
                    log_handler,
                    self._localizer.translate(
                        "log.processing_succeeded",
                        name=work_item.file_name,
                    ),
                )
            except WorkflowError as exc:
                localized_message = self._describe_workflow_error(exc)
                failures.append(
                    ProcessingFailure(file_name=work_item.file_name, message=localized_message)
                )
                emit(
                    log_handler,
                    self._localizer.translate(
                        "log.processing_failed_reason",
                        name=work_item.file_name,
                        reason=localized_message,
                    ),
                )
            except Exception as exc:
                localized_message = self._localizer.translate(
                    "error.unexpected_processing",
                    reason=str(exc),
                )
                failures.append(
                    ProcessingFailure(file_name=work_item.file_name, message=localized_message)
                )
                emit(
                    log_handler,
                    self._localizer.translate(
                        "log.processing_failed_reason",
                        name=work_item.file_name,
                        reason=localized_message,
                    ),
                )

        summary = ProcessingSummary(
            processed_count=len(work_items),
            success_count=len(extraction_results),
            failure_count=len(failures),
            skipped_count=0,
            output_path=inputs.output_workbook,
            failed_files=[failure.file_name for failure in failures],
            failures=failures,
        )

        if not extraction_results:
            message = self._localizer.translate("error.no_successful_pdfs")
            return WorkflowResult(
                success=False,
                summary=summary,
                message=message,
            )

        emit(log_handler, self._localizer.translate("log.export_start"))
        try:
            self._excel_service.export(
                template_workbook=inputs.template_workbook,
                output_workbook=inputs.output_workbook,
                extractions=extraction_results,
            )
        except WorkflowError as exc:
            localized_message = self._describe_workflow_error(exc)
            emit(
                log_handler,
                self._localizer.translate("log.export_failed", reason=localized_message),
            )
            return WorkflowResult(
                success=False,
                summary=summary,
                message=localized_message,
            )
        except Exception as exc:
            localized_message = self._localizer.translate(
                "error.unexpected_processing",
                reason=str(exc),
            )
            emit(
                log_handler,
                self._localizer.translate("log.export_failed", reason=localized_message),
            )
            return WorkflowResult(
                success=False,
                summary=summary,
                message=localized_message,
            )

        message = self._localizer.translate(
            "dialog.success.message",
            processed=summary.processed_count,
            succeeded=summary.success_count,
            failed=summary.failure_count,
        )
        emit(log_handler, self._localizer.translate("log.export_succeeded"))
        emit(log_handler, message)
        return WorkflowResult(success=True, summary=summary, message=message)

    def _format_validation_message(self, issues: list[ValidationIssue]) -> str:
        messages = [
            self._localizer.translate(f"validation.{issue.code}")
            for issue in issues
        ]
        return "\n".join(messages)

    def _describe_workflow_error(self, error: WorkflowError) -> str:
        return self._localizer.translate(error.message_key, **error.message_kwargs)
