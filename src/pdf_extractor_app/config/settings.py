"""Static application configuration."""

from __future__ import annotations

from dataclasses import dataclass

from ..domain.constants import DEFAULT_LANGUAGE, SUPPORTED_LANGUAGES


@dataclass(frozen=True)
class AppConfig:
    """Top-level app configuration for the MVP scaffold."""

    default_language: str = DEFAULT_LANGUAGE
    supported_languages: tuple[str, ...] = SUPPORTED_LANGUAGES
