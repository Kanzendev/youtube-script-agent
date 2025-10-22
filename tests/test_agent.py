"""
Unit tests for YouTube Script Creator Agent
"""

import pytest
from agent import (
    classify_intent,
    similarity,
    tokenize,
    extract_first_hook_line,
    HOOK_STYLES
)


class TestIntentClassification:
    def test_generate_script_intent(self):
        assert classify_intent("Create a script about AI") == "generate_script"
    
    def test_analyze_tone_intent(self):
        assert classify_intent("Analyze this transcript") == "analyze_tone"
    
    def test_replicate_tone_intent(self):
        assert classify_intent("Replicate the previous tone") == "replicate_tone"


class TestSimilarity:
    def test_identical_strings(self):
        score = similarity("Hello world", "Hello world")
        assert score == 1.0
    
    def test_completely_different(self):
        score = similarity("Hello world", "Goodbye universe")
        assert score < 0.3


class TestHookStyles:
    def test_hook_styles_exist(self):
        assert len(HOOK_STYLES) >= 12


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
