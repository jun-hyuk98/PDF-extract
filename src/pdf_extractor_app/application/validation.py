"""Input validation for the desktop workflow."""

from __future__ import annotations

from pathlib import Path

from ..domain.models import AppInputs, ValidationIssue


def validate_inputs(inputs: AppInputs) -> list[ValidationIssue]:
    """Validate file and folder inputs before processing begins."""
    issues: list[ValidationIssue] = []

    pdf_folder = Path(inputs.pdf_folder)
    if not pdf_folder.exists() or not pdf_folder.is_dir():
        issues.append(ValidationIssue(code="pdf_folder_missing", field="pdf_folder"))

    template_path = Path(inputs.template_workbook)
    if not template_path.exists() or not template_path.is_file():
        issues.append(
            ValidationIssue(code="template_missing", field="template_workbook")
        )

    output_path = Path(inputs.output_workbook)
    if not output_path.name:
        issues.append(
            ValidationIssue(code="output_missing", field="output_workbook")
        )
    elif output_path.suffix.lower() != ".xlsx":
        issues.append(
            ValidationIssue(code="output_extension_invalid", field="output_workbook")
        )

    output_parent = output_path.parent
    if output_path.name and not output_parent.exists():
        issues.append(
            ValidationIssue(code="output_parent_missing", field="output_workbook")
        )

    return issues

