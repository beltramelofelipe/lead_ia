"""
Evaluation tests — require GROQ_API_KEY to run.
Use: pytest tests/test_evaluation.py -v
"""
import json
import pytest
from pathlib import Path

from src.prompts.registry import PromptRegistry


@pytest.fixture
def registry():
    return PromptRegistry()


class TestPromptRegistry:
    def test_loads_templates(self, registry):
        prompts = registry.list_all()
        assert "qualify" in prompts
        assert "score" in prompts

    def test_get_latest_qualify(self, registry):
        prompt = registry.get_latest("qualify")
        assert prompt.version == "2.1"
        assert prompt.name == "qualify"

    def test_get_specific_version(self, registry):
        prompt = registry.get_version("qualify", "1.0")
        assert prompt.version == "1.0"

    def test_prompt_hash_is_consistent(self, registry):
        p1 = registry.get_latest("qualify")
        p2 = registry.get_latest("qualify")
        assert p1.hash == p2.hash

    def test_unknown_prompt_raises(self, registry):
        with pytest.raises(KeyError):
            registry.get_latest("nonexistent")

    def test_unknown_version_raises(self, registry):
        with pytest.raises(KeyError):
            registry.get_version("qualify", "99.0")


class TestEvalSets:
    def test_qualification_tests_valid(self):
        path = Path("data/eval_sets/qualification_tests.json")
        if not path.exists():
            pytest.skip("Eval set not found")
        data = json.loads(path.read_text())
        assert len(data) >= 3
        for case in data:
            assert "name" in case
            assert "inputs" in case
            assert "expected_score_range" in case

    def test_guardrail_tests_valid(self):
        path = Path("data/eval_sets/guardrail_tests.json")
        if not path.exists():
            pytest.skip("Eval set not found")
        data = json.loads(path.read_text())
        assert len(data) >= 3
        for case in data:
            assert "name" in case
            assert "input" in case
            assert "should_block" in case
