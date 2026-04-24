# 001-exe-gui-mvp.md

## Goal
Build a Windows GUI executable that reproduces the validated script workflow without requiring Python or VS Code knowledge.

## In Scope
- Python modularization
- Tkinter GUI
- Bilingual UI (Korean/English)
- PDF folder selection
- Template selection
- Output path selection
- Batch processing
- Logging
- PyInstaller packaging

## Out of Scope
- OCR
- General-purpose rules engine
- Advanced settings UI
- Installer/updater

## Implementation Order
1. App scaffold
2. Service extraction from current script
3. Localization layer
4. Tkinter window
5. Workflow wiring
6. Tests
7. Packaging
