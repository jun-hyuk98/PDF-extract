# ARCHITECTURE.md

## System Overview
This project is a Windows desktop GUI application that wraps an existing PDF-to-Excel workflow in a non-technical-user-friendly interface. It uses a template workbook, processes all PDFs in a selected folder, and writes one worksheet per PDF.

## Architecture Style
Layered local desktop application.

### Layers
1. **GUI Layer**
   - Tkinter window
   - File/folder pickers
   - Language selector (KO/EN)
   - Run button
   - Log view
   - Status dialogs

2. **Application Layer**
   - Orchestrates end-to-end workflow
   - Validates user inputs
   - Calls services in order
   - Pushes progress messages to GUI

3. **Domain Layer**
   - Input settings model
   - PDF work item model
   - Extraction result model
   - Processing summary model
   - Error/result status models

4. **Service Layer**
   - PDF discovery service
   - PDF text extraction service
   - Description parsing service
   - Worksheet naming service
   - Excel export service
   - Localization service

5. **Infrastructure Layer**
   - File system access
   - `pdfplumber`
   - `openpyxl`
   - Packaging config

## Proposed Package Layout
```text
src/pdf_extractor_app/
├── __init__.py
├── __main__.py
├── app.py
├── gui/
│   ├── __init__.py
│   ├── main_window.py
│   └── dialogs.py
├── application/
│   ├── __init__.py
│   └── workflow.py
├── domain/
│   ├── __init__.py
│   └── models.py
├── services/
│   ├── __init__.py
│   ├── pdf_service.py
│   ├── parsing_service.py
│   ├── excel_service.py
│   ├── naming_service.py
│   └── i18n_service.py
└── utils/
    ├── __init__.py
    └── paths.py
```

## End-to-End Workflow
1. User launches app.
2. User selects UI language: Korean or English.
3. User selects PDF folder.
4. User selects template workbook.
5. User selects output workbook path.
6. User clicks Run.
7. App validates inputs.
8. App discovers PDF files once, case-insensitive, with deduplication.
9. For each PDF:
   - extract text
   - parse `16. Description`
   - extract 49 numeric values
   - clone template sheet
   - clear required ranges
   - write values to target cells
10. Remove original template sheet.
11. Save workbook.
12. Show success or failure summary.

## Key Design Decisions
- **Tkinter** for MVP GUI because it is simple, built-in, and Windows-friendly.
- **Translation dictionary** for MVP localization instead of a heavier framework.
- **PyInstaller** for packaging.
- **Local-only paths** and files.
- **One log stream** surfaced both to console (optional) and GUI.

## Localization Design
All visible UI strings must flow through a small translation layer.

### Example keys
- `app.title`
- `label.pdf_folder`
- `button.browse`
- `button.run`
- `dialog.success.title`
- `dialog.error.title`
- `log.processing`

### Language handling
- Default language may be Korean if preferred by product owner.
- User can switch language before running.
- MVP may require restart for full relabeling, but live switching is preferred.

## Reliability Notes
- Treat missing folder / missing template / no PDFs / parse failures as expected failures with user-friendly messages.
- One PDF failing should not corrupt the whole workbook save flow; decide whether MVP aborts on first failure or skips failed PDFs and reports them.
- Keep sheet naming deterministic and Excel-safe.

## Packaging Notes
- Provide a clear `__main__.py` entrypoint.
- Keep runtime assets minimal.
- Ensure translation resources are bundled with the executable if stored externally.
