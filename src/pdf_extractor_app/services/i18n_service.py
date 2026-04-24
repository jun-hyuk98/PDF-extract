"""Localization service for Korean and English UI strings."""

from __future__ import annotations

from collections.abc import Mapping

from ..domain.constants import DEFAULT_LANGUAGE, SUPPORTED_LANGUAGES


TRANSLATIONS: dict[str, dict[str, str]] = {
    "ko": {
        "app.title": "PDF 추출 데스크톱 앱",
        "label.language": "언어",
        "label.pdf_folder": "PDF 폴더",
        "label.template_workbook": "템플릿 엑셀 파일",
        "label.output_workbook": "출력 엑셀 파일",
        "label.summary": "처리 결과",
        "section.inputs": "입력",
        "section.log": "처리 로그",
        "button.browse": "찾아보기",
        "button.save_as": "다른 이름으로 저장",
        "button.run": "실행",
        "button.clear_log": "로그 지우기",
        "button.running": "실행 중...",
        "summary.ready": "입력을 확인한 후 실행할 수 있습니다.",
        "summary.missing_inputs": "PDF 폴더, 템플릿 파일, 출력 파일 경로를 모두 선택해야 합니다.",
        "dialog.success.title": "완료",
        "dialog.error.title": "오류",
        "dialog.unexpected_error.message": "예상하지 못한 오류가 발생했습니다: {reason}",
        "dialog.success.message": "처리가 완료되었습니다. 전체 {processed}건, 성공 {succeeded}건, 실패 {failed}건",
        "filedialog.pdf_folder.title": "PDF 폴더 선택",
        "filedialog.template.title": "템플릿 엑셀 파일 선택",
        "filedialog.output.title": "출력 엑셀 파일 저장 위치 선택",
        "filetype.excel_workbook": "엑셀 통합 문서",
        "filetype.all_files": "모든 파일",
        "language.ko": "한국어",
        "language.en": "English",
        "log.start": "처리를 시작합니다.",
        "log.scan_folder": "선택한 폴더에서 PDF 파일을 검색합니다.",
        "log.pdfs_found": "PDF 파일 {count}개를 찾았습니다.",
        "log.processing_pdf": "{name} 처리 중",
        "log.processing_succeeded": "{name} 처리가 완료되었습니다.",
        "log.processing_failed_reason": "{name} 처리에 실패했습니다: {reason}",
        "log.export_start": "엑셀 워크북 생성을 시작합니다.",
        "log.export_succeeded": "엑셀 워크북 저장이 완료되었습니다.",
        "log.export_failed": "엑셀 워크북 저장에 실패했습니다: {reason}",
        "log.validation_failed": "입력값 검증에 실패했습니다.",
        "error.no_pdfs": "선택한 폴더에서 PDF 파일을 찾지 못했습니다.",
        "error.no_successful_pdfs": "처리에 성공한 PDF가 없어 엑셀 파일을 만들지 못했습니다.",
        "error.description_section_missing": "\"16. Description\" 구역을 찾지 못했습니다.",
        "error.not_enough_values": "필요한 측정값이 부족합니다. 필요 {expected}개, 발견 {found}개",
        "error.template_no_worksheets": "템플릿 엑셀 파일에 워크시트가 없습니다.",
        "error.output_save_failed": "출력 엑셀 파일을 저장하지 못했습니다: {path}",
        "error.workbook_export_failed": "엑셀 워크북 생성 중 오류가 발생했습니다.",
        "error.unexpected_processing": "예상하지 못한 처리 오류가 발생했습니다: {reason}",
        "validation.pdf_folder_missing": "선택한 PDF 폴더가 존재하지 않습니다.",
        "validation.template_missing": "선택한 템플릿 파일을 찾을 수 없습니다.",
        "validation.output_missing": "출력 엑셀 경로를 선택해야 합니다.",
        "validation.output_extension_invalid": "출력 파일은 .xlsx 확장자를 사용해야 합니다.",
        "validation.output_parent_missing": "출력 파일을 저장할 폴더가 존재하지 않습니다.",
    },
    "en": {
        "app.title": "PDF Extractor Desktop App",
        "label.language": "Language",
        "label.pdf_folder": "PDF Folder",
        "label.template_workbook": "Template Excel File",
        "label.output_workbook": "Output Excel File",
        "label.summary": "Summary",
        "section.inputs": "Inputs",
        "section.log": "Processing Log",
        "button.browse": "Browse",
        "button.save_as": "Save As",
        "button.run": "Run",
        "button.clear_log": "Clear Log",
        "button.running": "Running...",
        "summary.ready": "You can run the export after confirming the inputs.",
        "summary.missing_inputs": "Select the PDF folder, template workbook, and output workbook path before running.",
        "dialog.success.title": "Completed",
        "dialog.error.title": "Error",
        "dialog.unexpected_error.message": "An unexpected error occurred: {reason}",
        "dialog.success.message": "Processing completed. Total {processed}, succeeded {succeeded}, failed {failed}",
        "filedialog.pdf_folder.title": "Select PDF Folder",
        "filedialog.template.title": "Select Template Excel File",
        "filedialog.output.title": "Choose Output Excel File",
        "filetype.excel_workbook": "Excel Workbook",
        "filetype.all_files": "All Files",
        "language.ko": "한국어",
        "language.en": "English",
        "log.start": "Starting processing.",
        "log.scan_folder": "Scanning the selected folder for PDF files.",
        "log.pdfs_found": "Found {count} PDF files.",
        "log.processing_pdf": "Processing {name}",
        "log.processing_succeeded": "Finished processing {name}.",
        "log.processing_failed_reason": "Failed to process {name}: {reason}",
        "log.export_start": "Starting Excel workbook export.",
        "log.export_succeeded": "Excel workbook saved successfully.",
        "log.export_failed": "Failed to save the Excel workbook: {reason}",
        "log.validation_failed": "Input validation failed.",
        "error.no_pdfs": "No PDF files were found in the selected folder.",
        "error.no_successful_pdfs": "No PDFs were processed successfully, so no workbook was created.",
        "error.description_section_missing": "Could not find the 16. Description section.",
        "error.not_enough_values": "Not enough measurement values were found. Expected {expected}, found {found}.",
        "error.template_no_worksheets": "The template workbook does not contain any worksheets.",
        "error.output_save_failed": "The output workbook could not be saved: {path}",
        "error.workbook_export_failed": "An error occurred while generating the workbook.",
        "error.unexpected_processing": "An unexpected processing error occurred: {reason}",
        "validation.pdf_folder_missing": "The selected PDF folder does not exist.",
        "validation.template_missing": "The selected template workbook could not be found.",
        "validation.output_missing": "An output workbook path is required.",
        "validation.output_extension_invalid": "The output workbook must use the .xlsx extension.",
        "validation.output_parent_missing": "The output workbook folder does not exist.",
    },
}


class LocalizationService:
    """Resolve translated strings from message keys."""

    def __init__(
        self,
        *,
        default_language: str = DEFAULT_LANGUAGE,
        translations: Mapping[str, Mapping[str, str]] | None = None,
    ) -> None:
        self._translations = dict(translations or TRANSLATIONS)
        self._language = (
            default_language if default_language in SUPPORTED_LANGUAGES else DEFAULT_LANGUAGE
        )

    @property
    def language(self) -> str:
        """Return the current language code."""
        return self._language

    def set_language(self, language: str) -> None:
        """Switch the active language if it is supported."""
        if language in self._translations:
            self._language = language

    def translate(self, key: str, **kwargs: object) -> str:
        """Translate a message key with optional format arguments."""
        template = self._translations.get(self._language, {}).get(key)
        if template is None:
            template = self._translations[DEFAULT_LANGUAGE].get(key, key)
        if kwargs:
            return template.format(**kwargs)
        return template
