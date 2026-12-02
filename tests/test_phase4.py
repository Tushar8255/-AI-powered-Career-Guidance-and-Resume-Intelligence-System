import unittest
from unittest.mock import Mock, patch

from src.ai_suggestions import build_prompt, suggest
from src.ai_client import GeminiClient, AIError
from src.chatbot import interactive


REPORT = {
    "profile": {
        "technical_skills": ["python"],
        "projects": ["Demo contact a@example.com"],
        "keywords": ["private"]
    }
}


class Phase4Tests(unittest.TestCase):

    def test_prompt(self):

        p = build_prompt(REPORT, "projects")

        self.assertIn("Never invent", p)
        self.assertIn("Demo contact", p)
        self.assertNotIn("a@example.com", p)
        self.assertNotIn("private", p)

    def test_project_data_isolation(self):

        p = build_prompt(REPORT, "projects")

        self.assertIn("Demo contact", p)
        self.assertNotIn("python", p)
        self.assertNotIn("technical_skills", p)
        self.assertNotIn("career_recommendations", p)
        self.assertNotIn("job_matching", p)

    def test_summary_context(self):

        p = build_prompt(REPORT, "summary")

        self.assertIn("python", p)
        self.assertNotIn("private", p)
        self.assertNotIn("a@example.com", p)

    def test_email_redaction(self):

        p = build_prompt(REPORT, "projects")

        self.assertIn("[email removed]", p)
        self.assertNotIn("a@example.com", p)

    def test_mock_response(self):

        c = Mock()
        c.generate.return_value = "Example response"

        self.assertEqual(
            suggest(c, REPORT, "summary"),
            "Example response"
        )

    def test_invalid_task(self):

        with self.assertRaises(ValueError):
            build_prompt(REPORT, "invalid")

    @patch("src.ai_client.load_dotenv")
    @patch.dict("os.environ", {"GEMINI_API_KEY": ""})
    def test_missing_key(self, load):

        with self.assertRaises(AIError):
            GeminiClient()

    @patch("builtins.input", return_value="n")
    @patch("src.chatbot.GeminiClient")
    def test_consent(self, client, inp):

        interactive(REPORT)
        client.assert_not_called()

    def test_api_error(self):

        c = GeminiClient.__new__(GeminiClient)

        c.client = Mock()
        c.model = "test"

        c.client.models.generate_content.side_effect = Exception(
            "secret"
        )

        with self.assertRaisesRegex(AIError, "AI request failed"):
            c.generate("test")

    def test_empty_response(self):

        c = GeminiClient.__new__(GeminiClient)

        c.client = Mock()
        c.model = "test"

        c.client.models.generate_content.return_value.text = None

        with self.assertRaisesRegex(AIError, "no usable text"):
            c.generate("test")


if __name__ == "__main__":
    unittest.main()