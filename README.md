# PDF Extractor Desktop App Harness

Windows-first desktop utility scaffold for converting a folder of PDF measurement reports into a single Excel workbook based on a template.

This repository currently contains the initial production-oriented scaffold:
- Tkinter GUI
- Korean/English localization layer
- Application workflow orchestration
- Domain models and configuration
- PDF discovery, parsing, sheet naming, and Excel export services
- Basic tests for critical MVP behavior

## MVP Direction
- Preserve the trusted script workflow
- Keep the app local-only
- Keep packaging Windows-friendly
- Avoid overbuilding before the extraction and export logic are validated

## Local Run
1. Create and activate a virtual environment.
2. Install the project in editable mode:

```powershell
py -m pip install -e .
```

3. Launch the desktop app:

```powershell
py -m pdf_extractor_app
```

From the repository root, you can also use the stable script launcher:

```powershell
py .\run_pdf_extractor_app.py
```

You can also use the console entrypoint after installation:

```powershell
pdf-extractor-app
```

## Running Tests
The scaffold uses Python's built-in `unittest` runner.

```powershell
py -m unittest discover -s tests -p "test_*.py"
```

## Current Status
- The GUI, localization, validation, PDF discovery, parsing, and Excel export flow are wired.
- The app preserves the documented MVP behavior for `16. Description` extraction, 49-value truncation, template-based worksheet generation, and localized logging/dialogs.
- The remaining work is hardening against real sample PDFs/templates and packaging validation on Windows.

## Packaging Path
The project is structured for PyInstaller-based packaging in a later step. Runtime dependencies are intentionally conservative:
- `pdfplumber` for PDF text extraction
- `openpyxl` for Excel workbook manipulation

Tkinter is provided by the Python standard library and is the intended GUI framework for the MVP.

## Windows Packaging
The MVP packaging path uses PyInstaller in `onedir` mode for reliability with a Tkinter desktop app.

Build the executable from the repository root:

```powershell
py -m PyInstaller --noconfirm --clean pdf_extractor_app.spec
```

The packaged application is created here:

```text
dist\PDFExtractorDesktopApp\
```

The main executable is:

```text
dist\PDFExtractorDesktopApp\PDFExtractorDesktopApp.exe
```

To run the packaged app locally:

```powershell
.\dist\PDFExtractorDesktopApp\PDFExtractorDesktopApp.exe
```

Packaging notes:
- The build is `onedir`, not `onefile`.
- No external translation files are required because bilingual UI strings are embedded in Python modules.
- The packaged app still reads PDFs, template workbooks, and output paths from locations chosen by the user at runtime.
- No icon file is currently configured, so the default executable icon is used.
