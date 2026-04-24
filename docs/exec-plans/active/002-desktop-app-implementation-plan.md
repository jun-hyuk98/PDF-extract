# 002 Desktop App Implementation Plan

## Goal
Build a Windows desktop GUI application that reproduces the current trusted PDF-to-Excel script workflow, adds Korean/English UI support, and remains suitable for PyInstaller-based `.exe` packaging.

## MVP Principles
- Preserve trusted script behavior first.
- Optimize for clarity over flexibility.
- Non-programmer usability beats feature breadth.
- Bilingual UI is a product requirement, not a nice-to-have.

## MVP Scope
- One-screen Tkinter desktop app for Windows.
- User selects a PDF folder.
- User selects a template Excel workbook.
- User selects an output Excel file path.
- User chooses UI language: Korean or English.
- App scans the selected folder once for PDF files using case-insensitive extension handling.
- App avoids duplicate processing caused by `.pdf` and `.PDF` matching.
- App extracts text from each PDF with `pdfplumber`.
- App parses the `16. Description` section.
- App extracts exactly 49 numeric values per successfully processed PDF.
- App creates one worksheet per successfully processed PDF using the template sheet as the base.
- App reports failed PDFs clearly in the processing log and final summary.
- App preserves workbook rules:
  - `E4:E32` remains blank.
  - `O4:O52` receives point values `1..49`.
  - `P4:P52` receives extracted values.
- App shows read-only processing logs in the GUI.
- App shows a clear completion message for first-time users.

## Explicitly Out of Scope
- OCR.
- Advanced extraction rule editing.
- Multi-user or cloud features.
- Background scheduling.
- Installer or auto-updater.
- Broader PDF parsing features beyond the current script workflow.

## Architecture Modules
### GUI Layer
- `main_window`
  - Hosts the language selector, path inputs, browse actions, run action, completion summary, and log area on a single screen.
- `dialogs`
  - Owns success, error, and confirmation dialogs.
- `view_models` or equivalent lightweight state holder
  - Tracks selected paths, current language, run state, and summary text.

### Application Layer
- `workflow`
  - Orchestrates validation, discovery, extraction, workbook generation, save, and summary reporting.
- `input_validation`
  - Verifies folder, template path, output path, and basic preconditions before processing.
- `log_dispatch`
  - Routes progress and result messages to the GUI log area in a consistent format.

### Domain Layer
- `models`
  - `AppSettings`
  - `PdfWorkItem`
  - `ExtractionResult`
  - `WorkbookWriteResult`
  - `ProcessingSummary`
  - `ProcessingError`
- `constants`
  - Cell ranges, point count, supported language codes, and template-writing rules.

### Service Layer
- `pdf_discovery_service`
  - Finds PDF inputs once, normalizes extension handling, and prevents duplicate work items.
- `pdf_text_extraction_service`
  - Extracts text from each PDF using `pdfplumber`.
- `description_parsing_service`
  - Isolates the `16. Description` section and extracts the expected 49 numeric values.
- `worksheet_naming_service`
  - Produces deterministic, Excel-safe worksheet names and resolves collisions.
- `excel_export_service`
  - Loads template workbook, clones template sheet, enforces blank and write ranges, removes the original template sheet when appropriate, and saves output safely.
- `localization_service`
  - Resolves all UI, dialog, validation, and log strings from centralized message keys for `ko` and `en`.

### Infrastructure Layer
- `filesystem`
  - Thin wrappers for path checks, folder scans, and save-path safety checks.
- `pdf_backend`
  - `pdfplumber` integration.
- `excel_backend`
  - `openpyxl` integration.
- `packaging`
  - PyInstaller entrypoint and asset inclusion rules.

## Bilingual UI Requirements
- The app must expose a visible language selector for `한국어` and `English`.
- All visible text must flow through a localization layer rather than being hardcoded in widgets where practical.
- MVP localization should use a centralized translation dictionary keyed by message id.
- Minimum localized surfaces:
  - Window title.
  - Section labels.
  - Buttons and browse actions.
  - Dialog titles and body messages.
  - Validation messages.
  - Log headings, prefixes, and final summaries.
- Language choice should be available before processing starts.
- Preferred behavior is live UI relabeling when language changes; restart-only relabeling is acceptable only if implementation simplicity requires it for MVP.
- Terminology should remain consistent across both languages so file-picking and result interpretation are easy for non-technical users.

## Service Boundaries
### GUI responsibilities
- Collect user input.
- Render translated labels and messages.
- Disable `Run` while processing.
- Display real-time logs and completion dialogs.
- Avoid embedding extraction or workbook logic.

### Workflow responsibilities
- Validate inputs before starting.
- Call services in the correct order.
- Emit user-readable progress events.
- Aggregate failures into a final summary with clear per-file reporting.

### Discovery responsibilities
- Scan the selected folder once.
- Match `.pdf` case-insensitively.
- Prevent duplicate processing for the same file path.

### Parsing responsibilities
- Preserve the current script's extraction behavior as the source of truth.
- Fail clearly when `16. Description` cannot be parsed or fewer than 49 values are found.
- Return structured results rather than writing directly to Excel.

### Excel responsibilities
- Own workbook creation and saving.
- Clone the template worksheet per PDF.
- Ensure `E4:E32` is blank.
- Write points `1..49` to `O4:O52`.
- Write extracted values to `P4:P52`.
- Keep output deterministic and Excel-safe.

### Localization responsibilities
- Centralize string keys and translations.
- Support both GUI labels and runtime log/error messages.
- Avoid business logic branching based on translated text.

## What Must Remain From Existing Script Logic
- The end-to-end user workflow: open the app, choose language, choose PDF folder, choose template workbook, choose output path, run batch processing, and review the completion message.
- `pdfplumber`-based PDF text extraction.
- Parsing focused on the `16. Description` section.
- Extraction of 49 numeric values per valid PDF.
- One worksheet per processed PDF using the template as the base.
- Workbook placement rules:
  - `E4:E32` stays blank.
  - `O4:O52` contains point numbers.
  - `P4:P52` contains extracted values.
- Case-insensitive PDF discovery without duplicate processing.
- Predictable output workbook structure over new feature breadth.

## Implementation Order
1. Lock down the current script behavior as the reference workflow and document edge-case expectations.
2. Create the package scaffold and entrypoint for a layered desktop app.
3. Extract domain models and constants for paths, results, ranges, and point counts.
4. Implement PDF discovery and deduplication service.
5. Implement PDF text extraction service around `pdfplumber`.
6. Implement description parsing service that preserves the existing script logic for `16. Description` and 49-value extraction.
7. Implement worksheet naming and Excel export services with deterministic workbook rules.
8. Add input validation and workflow orchestration with structured logging hooks.
9. Add localization service with Korean and English message dictionaries.
10. Build the Tkinter GUI and wire it to the workflow, logs, dialogs, and language selector.
11. Add tests for core logic: discovery, parsing, workbook writing, sheet naming, and localization key coverage.
12. Add PyInstaller packaging configuration and perform a Windows packaging verification pass.

## Packaging Considerations
- Provide a clear executable entrypoint such as `__main__.py`.
- Prefer Tkinter, `pdfplumber`, and `openpyxl` as the MVP dependency set to keep packaging straightforward.
- Ensure translation resources are bundled, whether embedded in Python modules or included as data files.
- Avoid runtime assumptions that require VS Code, Python installation, or environment variables.
- Validate that file dialogs, workbook writing, and logging work in a packaged Windows executable.
- Confirm behavior when the output workbook is locked by Excel and surface a localized user-facing message.
- Keep packaging local-only with no cloud calls, no credential requirements, and no admin privilege requirement.

## MVP Acceptance Checks
- Non-technical Windows user can complete the full workflow from the GUI without editing code.
- A first-time user can complete the workflow on one screen with explicit visible inputs and actions.
- Korean and English UI labels are both usable and consistent.
- PDF discovery is case-insensitive and does not duplicate work.
- Valid PDFs produce one worksheet each with the required cell outputs.
- Failed PDFs are reported clearly without ambiguous status messaging.
- `E4:E32`, `O4:O52`, and `P4:P52` follow the specified rules.
- Logs and final summaries are visible in the app.
- The app can be packaged into a Windows `.exe`.
