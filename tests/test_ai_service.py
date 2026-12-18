import unittest
from unittest.mock import patch

from ai_service import generate_guidance


MATCH = {
    "score": 70,
    "explanation": "Python is listed.",
    "evidence_map": [
        {
            "name": "Python",
            "is_required": True,
            "status": "self_reported",
            "suggestion": "Add evidence."
        }
    ]
}


class AIFallbackTests(unittest.TestCase):

    def test_primary_success(self):
        with patch.dict("os.environ", {
            "GEMINI_API_KEY": "mock",
            "GROQ_API_KEY": "mock"
        }):
            with patch(
                "ai_service.call_gemini",
                return_value="Primary"
            ) as primary, patch(
                "ai_service.call_groq"
            ) as secondary:

                result = generate_guidance(MATCH, True)

                self.assertEqual(result["provider"], "gemini")
                primary.assert_called_once()
                secondary.assert_not_called()

    def test_secondary_success(self):
        with patch.dict("os.environ", {
            "GEMINI_API_KEY": "mock",
            "GROQ_API_KEY": "mock"
        }):
            with patch(
                "ai_service.call_gemini",
                side_effect=TimeoutError
            ), patch(
                "ai_service.call_groq",
                return_value="Secondary"
            ):
                result = generate_guidance(MATCH, True)

                self.assertEqual(result["provider"], "groq")

    def test_both_fail(self):
        with patch.dict("os.environ", {
            "GEMINI_API_KEY": "mock",
            "GROQ_API_KEY": "mock"
        }):
            with patch(
                "ai_service.call_gemini",
                side_effect=TimeoutError
            ), patch(
                "ai_service.call_groq",
                side_effect=TimeoutError
            ):
                result = generate_guidance(MATCH, True)

                self.assertEqual(result["provider"], "rule-based")
                self.assertEqual(result["match_score"], 70)

    def test_no_permission(self):
        with patch(
            "ai_service.call_gemini"
        ) as primary, patch(
            "ai_service.call_groq"
        ) as secondary:

            result = generate_guidance(MATCH)

            self.assertEqual(result["provider"], "rule-based")
            primary.assert_not_called()
            secondary.assert_not_called()


if __name__ == "__main__":
    unittest.main()