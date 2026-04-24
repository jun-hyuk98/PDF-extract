"""Stable top-level launcher for local script execution and PyInstaller."""

from __future__ import annotations

import sys
from pathlib import Path


def _ensure_src_on_path() -> None:
    repo_root = Path(__file__).resolve().parent
    src_path = repo_root / "src"
    src_path_str = str(src_path)
    if src_path_str not in sys.path:
        sys.path.insert(0, src_path_str)


def main() -> int:
    _ensure_src_on_path()
    from pdf_extractor_app.app import main as app_main

    return app_main()


if __name__ == "__main__":
    raise SystemExit(main())
