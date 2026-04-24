# AGENTS.md

## Project Mission
Build a Windows desktop utility that converts a folder of PDF measurement reports into a single Excel workbook using a template. The app must preserve the proven behavior of the current script while making it usable by non-programmers.

## Product Constraints
- Desktop-first, Windows-first.
- Local-only processing.
- No cloud dependency.
- Primary user flow must work without VS Code or Python knowledge.
- Final deliverable must be packageable as a Windows `.exe`.
- UI must support **Korean and English language selection**.

## Current Script Behavior To Preserve
- User chooses a PDF folder.
- User chooses a template Excel workbook.
- User chooses an output Excel path.
- App scans PDFs in the chosen folder.
- App extracts text from each PDF with `pdfplumber`.
- App parses the `16. Description` section.
- App extracts 49 numeric values per PDF.
- App creates one worksheet per PDF using the template sheet as the base.
- `E4:E32` must remain blank.
- `O4:O52` receives point numbers 1..49.
- `P4:P52` receives extracted values.
- Duplicate processing from `.pdf` / `.PDF` case-insensitive matching must not happen.

## Engineering Priorities
1. Correctness of extracted data.
2. Predictable workbook output.
3. Simplicity for non-technical users.
4. Clear logs and understandable errors.
5. Straightforward Windows packaging.
6. Maintainable modular Python code.

## Architecture Rules
- Keep GUI separate from business logic.
- Keep extraction logic separate from Excel writing logic.
- Keep file system and persistence logic separate from domain logic.
- Prefer small, testable services over one large script.
- Any UI text must be localization-ready from the start.

## UI / Localization Rules
- The app must allow the user to choose **한국어 / English**.
- Language choice should affect visible labels, buttons, dialogs, log headings, and result messages.
- Avoid hardcoding visible strings directly in widget creation when possible.
- Prefer a simple translation dictionary or resource module for MVP.

## Allowed MVP Scope
- Folder selection
- Template file selection
- Output file selection
- Run button
- Read-only processing log area
- Success/failure dialogs
- Korean/English UI switch

## Out of Scope For MVP
- OCR
- Manual region selection
- Complex rules editor
- Multi-user support
- Cloud sync
- Background scheduler
- Installer/updater

## Expected Deliverables
- Repo docs
- Python application scaffold
- Core services
- Tkinter GUI
- Tests for core logic
- PyInstaller-based Windows packaging path
