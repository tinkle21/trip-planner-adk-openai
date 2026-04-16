"""
Unit tests for the prompt loader.
Run: pytest tests/unit/test_prompt_loader.py -v
"""

from __future__ import annotations

import pytest

from src.core.prompt_loader import PromptLoader, get_prompt_loader


class TestPromptLoader:
    def test_loads_orchestrator_instruction(self):
        loader = get_prompt_loader()
        instruction = loader.get_instruction("orchestrator.yaml")
        assert "Trip Planner Orchestrator" in instruction
        assert "booking_agent" in instruction
        assert "experience_agent" in instruction
        assert "budget_agent" in instruction

    def test_loads_booking_agent(self):
        loader = get_prompt_loader()
        instruction = loader.get_instruction("booking_agent.yaml")
        assert "flight_booking_skill" in instruction
        assert "hotel_booking_skill" in instruction

    def test_loads_skills_subkeys(self):
        loader = get_prompt_loader()
        result = loader.get("skills.yaml", "flight_booking")
        assert "instruction" in result

    def test_missing_key_raises(self):
        loader = get_prompt_loader()
        with pytest.raises(KeyError):
            loader.get("orchestrator.yaml", "nonexistent_key")

    def test_missing_file_raises(self):
        loader = get_prompt_loader()
        with pytest.raises(FileNotFoundError):
            loader.get("does_not_exist.yaml", "key")

    def test_variable_interpolation(self, tmp_path):
        # Create a temp prompt file with variables
        prompt_file = tmp_path / "test.yaml"
        prompt_file.write_text("greeting: 'Hello {name}, welcome to {city}!'")

        loader = PromptLoader(prompts_dir=tmp_path)
        result = loader.get("test.yaml", "greeting", name="Ashish", city="Melbourne")
        assert result == "Hello Ashish, welcome to Melbourne!"
