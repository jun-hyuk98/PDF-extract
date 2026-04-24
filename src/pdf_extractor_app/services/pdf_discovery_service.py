"""PDF discovery service with case-insensitive deduplication."""

from __future__ import annotations

from pathlib import Path

from ..domain.models import PdfWorkItem


class PdfDiscoveryService:
    """Discover PDFs once and prevent duplicate processing."""

    def discover(self, folder_path: str) -> list[PdfWorkItem]:
        """Return discovered PDFs with case-insensitive extension matching."""
        folder = Path(folder_path)
        if not folder.exists() or not folder.is_dir():
            return []

        seen_paths: set[str] = set()
        items: list[PdfWorkItem] = []
        for path in sorted(folder.iterdir(), key=lambda item: item.name.lower()):
            if not path.is_file():
                continue
            if path.suffix.lower() != ".pdf":
                continue

            normalized = str(path.resolve()).lower()
            if normalized in seen_paths:
                continue

            seen_paths.add(normalized)
            items.append(
                PdfWorkItem(
                    path=str(path),
                    file_name=path.name,
                    stem=path.stem,
                )
            )
        return items

