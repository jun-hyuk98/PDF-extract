from __future__ import annotations

import unittest

from pdf_extractor_app.services.i18n_service import LocalizationService


class LocalizationServiceTests(unittest.TestCase):
    def test_translates_known_key_for_default_language(self) -> None:
        service = LocalizationService(default_language="en")

        self.assertEqual(service.translate("button.run"), "Run")

    def test_switches_language(self) -> None:
        service = LocalizationService(default_language="en")

        service.set_language("ko")

        self.assertEqual(service.translate("button.run"), "실행")

    def test_translates_korean_language_label(self) -> None:
        service = LocalizationService(default_language="ko")

        self.assertEqual(service.translate("language.ko"), "한국어")

    def test_falls_back_to_key_when_missing(self) -> None:
        service = LocalizationService(default_language="en")

        self.assertEqual(service.translate("missing.key"), "missing.key")

    def test_keeps_required_keys_in_both_languages(self) -> None:
        service = LocalizationService(default_language="en")
        required_keys = {
            "app.title",
            "button.run",
            "dialog.error.title",
            "error.no_pdfs",
            "error.not_enough_values",
            "validation.template_missing",
        }

        for key in required_keys:
            service.set_language("en")
            self.assertNotEqual(service.translate(key), key)
            service.set_language("ko")
            self.assertNotEqual(service.translate(key), key)
