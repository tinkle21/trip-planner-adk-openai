"""
Prompt template loader.
Reads prompt instructions from YAML files in the prompts/ directory.
Supports variable interpolation using {variable_name} syntax.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"


class PromptLoader:
    """Loads and renders prompt templates from YAML files."""

    def __init__(self, prompts_dir: Path = PROMPTS_DIR):
        self._prompts_dir = prompts_dir
        self._cache: dict[str, dict[str, Any]] = {}

    def _load_file(self, filename: str) -> dict[str, Any]:
        """Load and cache a YAML prompt file."""
        if filename not in self._cache:
            filepath = self._prompts_dir / filename
            if not filepath.exists():
                raise FileNotFoundError(f"Prompt file not found: {filepath}")
            with open(filepath, "r", encoding="utf-8") as f:
                self._cache[filename] = yaml.safe_load(f)
        return self._cache[filename]

    def get(self, filename: str, key: str, **variables: str) -> str:
        """
        Load a prompt template and render with variables.

        Supports dotted key paths for nested YAML (e.g., "flight_booking.instruction").

        Args:
            filename: YAML file name (e.g., "orchestrator.yaml")
            key: Key or dotted path in the YAML file (e.g., "instruction" or "flight_booking.instruction")
            **variables: Variables to interpolate into the template

        Returns:
            Rendered prompt string
        """
        data = self._load_file(filename)
        parts = key.split(".")
        template: Any = data
        for part in parts:
            if not isinstance(template, dict):
                raise KeyError(f"Key path '{key}' not found in {filename}")
            template = template.get(part, "")
        if not template:
            raise KeyError(f"Key '{key}' not found in {filename}")
        if not isinstance(template, str):
            raise TypeError(
                f"Key '{key}' in {filename} resolved to {type(template).__name__}, expected str. "
                f"Use a dotted path (e.g., '{key}.instruction') to reach a string value."
            )
        if variables:
            template = template.format(**variables)
        return template.strip()

    def get_system(self, filename: str, **variables: str) -> str:
        """Shortcut to load the 'system' key from a prompt file."""
        return self.get(filename, "system", **variables)

    def get_instruction(self, filename: str, **variables: str) -> str:
        """Shortcut to load the 'instruction' key from a prompt file."""
        return self.get(filename, "instruction", **variables)


@lru_cache
def get_prompt_loader() -> PromptLoader:
    """Cached singleton prompt loader."""
    return PromptLoader()
