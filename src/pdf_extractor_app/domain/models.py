"""Core domain models for the desktop app."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True, frozen=True)
class AppInputs:
    """User-provided settings for a processing run."""

    pdf_folder: str
    template_workbook: str
    output_workbook: str
    language: str


@dataclass(slots=True, frozen=True)
class PdfWorkItem:
    """A single PDF discovered for processing."""

    path: str
    file_name: str
    stem: str


@dataclass(slots=True)
class ExtractionResult:
    """Parsed extraction output for a single PDF."""

    source_path: str
    values: list[float] = field(default_factory=list)
    sheet_name: str = ""
    section_text: str = ""


@dataclass(slots=True, frozen=True)
class ProcessingFailure:
    """A single per-file processing failure."""

    file_name: str
    message: str


@dataclass(slots=True, frozen=True)
class ValidationIssue:
    """A user-fixable validation issue."""

    code: str
    field: str


@dataclass(slots=True)
class ProcessingSummary:
    """Summary of a workflow run."""

    processed_count: int
    success_count: int
    failure_count: int
    skipped_count: int
    output_path: str
    failed_files: list[str] = field(default_factory=list)
    failures: list[ProcessingFailure] = field(default_factory=list)


@dataclass(slots=True)
class WorkflowResult:
    """High-level workflow outcome for the UI."""

    success: bool
    summary: ProcessingSummary
    message: str
    validation_issues: list[ValidationIssue] = field(default_factory=list)


class WorkflowError(Exception):
    """Base error for workflow-facing service failures."""

    def __init__(self, message_key: str, **message_kwargs: object) -> None:
        super().__init__(message_key)
        self.message_key = message_key
        self.message_kwargs = message_kwargs


class DescriptionSectionNotFoundError(WorkflowError):
    """Raised when the 16. Description section cannot be found."""

    def __init__(self) -> None:
        super().__init__("error.description_section_missing")


class NotEnoughValuesError(WorkflowError):
    """Raised when fewer than the required values are found."""

    def __init__(self, *, expected: int, found: int) -> None:
        super().__init__(
            "error.not_enough_values",
            expected=expected,
            found=found,
        )


class WorkbookExportError(WorkflowError):
    """Raised when workbook export fails."""
