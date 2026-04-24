# FRONTEND.md

## UI Framework
Tkinter for MVP.

## Why Tkinter
- Standard library
- Small dependency surface
- Good enough for internal utility UI
- Easy PyInstaller packaging

## UI Components
- `Combobox` or `OptionMenu` for language selection
- `Entry` + `Browse` button for PDF folder
- `Entry` + `Browse` button for template Excel
- `Entry` + `Save As` button for output Excel
- `Button` for Run
- `ScrolledText` for logs
- `messagebox` for final results and fatal errors

## Localization Requirement
The UI must expose both Korean and English.

### Minimum localized elements
- Window title
- Section labels
- Buttons
- Dialog titles/messages
- Log prefixes
- Validation messages

## UI Behavior
- Disable Run while processing.
- Append logs in real time.
- Keep log area read-only.
- Show clear completion summary.
