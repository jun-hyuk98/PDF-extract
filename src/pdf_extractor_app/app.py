"""Application entrypoint and dependency wiring."""

from __future__ import annotations

from .application.workflow import WorkflowCoordinator
from .config.settings import AppConfig
from .gui.main_window import MainWindow
from .services.excel_service import ExcelExportService
from .services.i18n_service import LocalizationService
from .services.naming_service import WorksheetNamingService
from .services.parsing_service import DescriptionParsingService
from .services.pdf_discovery_service import PdfDiscoveryService
from .services.pdf_text_extraction_service import PdfTextExtractionService


def build_application() -> MainWindow:
    """Build and return the main application window."""
    config = AppConfig()
    localization = LocalizationService(default_language=config.default_language)
    workflow = WorkflowCoordinator(
        localizer=localization,
        discovery_service=PdfDiscoveryService(),
        text_extraction_service=PdfTextExtractionService(),
        parsing_service=DescriptionParsingService(),
        naming_service=WorksheetNamingService(),
        excel_service=ExcelExportService(),
    )
    return MainWindow(config=config, localizer=localization, workflow=workflow)


def main() -> int:
    """Launch the desktop application."""
    window = build_application()
    window.run()
    return 0
