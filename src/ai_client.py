"""Reliable Gemini API adapter."""

import os
import time
from pathlib import Path
from dotenv import load_dotenv


class AIError(RuntimeError):
    pass


class GeminiClient:

    def __init__(self):

        load_dotenv(
            Path(__file__).resolve().parents[1] / ".env"
        )

        key = os.getenv("GEMINI_API_KEY", "").strip()

        if not key:
            raise AIError(
                "Set GEMINI_API_KEY in .env before using AI features."
            )

        self.model = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.1-flash-lite"
        ).strip()

        self.fallback_model = os.getenv(
            "GEMINI_FALLBACK_MODEL",
            "gemini-2.5-flash-lite"
        ).strip()

        try:
            from google import genai
            from google.genai import types

            self.client = genai.Client(
                api_key=key,
                http_options=types.HttpOptions(
                    timeout=60000
                )
            )

        except ImportError:
            raise AIError(
                "Install google-genai using requirements.txt."
            ) from None

    def generate(self, prompt):

        if not isinstance(prompt, str) or not prompt.strip():
            raise AIError("AI prompt cannot be empty.")

        models = list(dict.fromkeys(
            model for model in
            [self.model, getattr(self, "fallback_model", "")]
            if model
        ))

        last_error = "AI service unavailable."

        messages = {
            "400": "API rejected the request.",
            "401": "Invalid API credentials.",
            "403": "API access denied.",
            "404": "Selected model unavailable.",
            "408": "API request timed out.",
            "429": "API quota or rate limit reached.",
            "500": "Gemini internal server error.",
            "502": "Gemini gateway error.",
            "503": "Gemini server temporarily unavailable.",
            "504": "Gemini gateway timeout."
        }

        retryable = {
            "408", "500", "502", "503", "504"
        }

        for model in models:

            for attempt in range(2):

                try:

                    response = self.client.models.generate_content(
                        model=model,
                        contents=prompt
                    )

                    result = response.text

                    if not result or not result.strip():
                        last_error = "AI returned no usable text."
                        break

                    return result.strip()

                except Exception as exc:

                    code = str(
                        getattr(exc, "code", "")
                    )

                    error_type = type(exc).__name__

                    last_error = messages.get(
                        code,
                        f"AI request failed ({error_type})."
                    )

                    if code in {"400", "401", "403", "429"}:
                        raise AIError(last_error) from None

                    if code == "404":
                        break

                    if (
                        code in retryable
                        or error_type in {
                            "TimeoutError",
                            "ReadTimeout",
                            "ConnectTimeout",
                            "ConnectError"
                        }
                    ):

                        if attempt == 0:
                            print(
                                "Temporary AI failure. Retrying..."
                            )

                            time.sleep(2)
                            continue

                    break

            if model != models[-1]:
                print("Trying fallback Gemini model...")

        raise AIError(last_error)