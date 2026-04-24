"""UI-independent presentation helpers for the Tkinter GUI."""

from __future__ import annotations

from dataclasses import dataclass

from ..domain.models import AppInputs
from ..services.i18n_service import LocalizationService


@dataclass(frozen=True, slots=True)
class LanguageOption:
    """A displayable language choice for the GUI."""

    code: str
    label: str


def build_language_options(localizer: LocalizationService) -> list[LanguageOption]:
    """Return display labels for the supported GUI languages."""
    return [
        LanguageOption(code="ko", label=localizer.translate("language.ko")),
        LanguageOption(code="en", label=localizer.translate("language.en")),
    ]


def has_required_inputs(inputs: AppInputs) -> bool:
    """Return True when the user has entered all required paths."""
    return bool(
        inputs.pdf_folder.strip()
        and inputs.template_workbook.strip()
        and inputs.output_workbook.strip()
    )


def build_summary_text(localizer: LocalizationService, inputs: AppInputs) -> str:
    """Return the current summary/help text for the form state."""
    if has_required_inputs(inputs):
        return localizer.translate("summary.ready")
    return localizer.translate("summary.missing_inputs")
