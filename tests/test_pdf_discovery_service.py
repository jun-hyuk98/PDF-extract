from __future__ import annotations

import unittest
from unittest.mock import Mock, patch

from pdf_extractor_app.services.pdf_discovery_service import PdfDiscoveryService


class PdfDiscoveryServiceTests(unittest.TestCase):
    def test_discovers_case_insensitive_pdf_extensions(self) -> None:
        pdf_a = Mock()
        pdf_a.is_file.return_value = True
        pdf_a.suffix = ".pdf"
        pdf_a.name = "a.pdf"
        pdf_a.stem = "a"
        pdf_a.resolve.return_value = "C:/reports/a.pdf"
        pdf_a.__str__ = Mock(return_value="C:/reports/a.pdf")

        pdf_b = Mock()
        pdf_b.is_file.return_value = True
        pdf_b.suffix = ".PDF"
        pdf_b.name = "b.PDF"
        pdf_b.stem = "b"
        pdf_b.resolve.return_value = "C:/reports/b.PDF"
        pdf_b.__str__ = Mock(return_value="C:/reports/b.PDF")

        not_pdf = Mock()
        not_pdf.is_file.return_value = True
        not_pdf.suffix = ".txt"
        not_pdf.name = "c.txt"

        with patch("pdf_extractor_app.services.pdf_discovery_service.Path") as path_cls:
            folder = path_cls.return_value
            folder.exists.return_value = True
            folder.is_dir.return_value = True
            folder.iterdir.return_value = [pdf_b, not_pdf, pdf_a]

            items = PdfDiscoveryService().discover("C:/reports")

        self.assertEqual([item.file_name for item in items], ["a.pdf", "b.PDF"])

    def test_returns_empty_list_for_missing_folder(self) -> None:
        items = PdfDiscoveryService().discover("Z:/folder/that/does/not/exist")

        self.assertEqual(items, [])

    def test_deduplicates_when_resolved_path_matches_case_insensitively(self) -> None:
        pdf_a = Mock()
        pdf_a.is_file.return_value = True
        pdf_a.suffix = ".pdf"
        pdf_a.name = "a.pdf"
        pdf_a.stem = "a"
        pdf_a.resolve.return_value = "C:/reports/a.pdf"
        pdf_a.__str__ = Mock(return_value="C:/reports/a.pdf")

        pdf_duplicate = Mock()
        pdf_duplicate.is_file.return_value = True
        pdf_duplicate.suffix = ".PDF"
        pdf_duplicate.name = "A.PDF"
        pdf_duplicate.stem = "A"
        pdf_duplicate.resolve.return_value = "C:/REPORTS/A.PDF"
        pdf_duplicate.__str__ = Mock(return_value="C:/REPORTS/A.PDF")

        with patch("pdf_extractor_app.services.pdf_discovery_service.Path") as path_cls:
            folder = path_cls.return_value
            folder.exists.return_value = True
            folder.is_dir.return_value = True
            folder.iterdir.return_value = [pdf_a, pdf_duplicate]

            items = PdfDiscoveryService().discover("C:/reports")

        self.assertEqual([item.file_name for item in items], ["a.pdf"])
