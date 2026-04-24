# DESIGN.md

## Product Goal
Turn a developer-only Python script into a simple desktop utility that non-programmers can use to batch-convert PDF measurement reports into an Excel workbook.

## Primary User
- Research lab operator
- Process engineer
- Technician
- Colleague who does not use Python/VS Code

## Core User Needs
- No code editing
- No command line required
- Clear file selection
- Fast batch execution
- Trustworthy output structure
- Understandable Korean/English UI

## MVP UX Principles
- One screen is enough.
- User inputs should be explicit and visible.
- Errors should say what to fix.
- Keep terminology consistent across Korean and English.
- Avoid hidden settings.

## MVP Screen Layout
### Top section
- Language selector: `한국어 | English`
- App title

### Input section
- PDF folder path field + browse button
- Template Excel path field + browse button
- Output Excel path field + save-as button

### Action section
- Run button
- Optional Clear Log button

### Log section
- Read-only multiline processing log
- Final summary line

## User Flow
1. Launch app.
2. Choose Korean or English.
3. Browse to PDF folder.
4. Browse to template workbook.
5. Choose output workbook location.
6. Click Run.
7. Watch logs.
8. Receive completion dialog.
9. Open output file if desired.

## Error UX
Examples:
- "선택한 PDF 폴더가 존재하지 않습니다."
- "템플릿 엑셀 파일을 찾을 수 없습니다."
- "폴더 안에서 PDF 파일을 찾지 못했습니다."
- "이 PDF에서 49개 측정값을 찾지 못했습니다."
- English equivalents must be available.

## Output Guarantees
- One worksheet per processed PDF.
- No duplicate processing due to extension case.
- `E4:E32` blank.
- `O4:O52` points.
- `P4:P52` values.
