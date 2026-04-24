# bilingual-ui.md

## Requirement
The app must let the user choose Korean or English.

## MVP Approach
- Maintain a translation dictionary keyed by message id.
- Keep all visible strings centralized.
- Localize logs and dialogs in addition to labels.

## Example
```python
translations = {
    "ko": {"button.run": "실행"},
    "en": {"button.run": "Run"},
}
```
