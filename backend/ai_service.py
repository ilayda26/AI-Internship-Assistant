import os
import logging
from pathlib import Path
from dotenv import load_dotenv

from ai_prompts import build_guidance_prompt


load_dotenv(Path(__file__).resolve().parent / ".env")

logger = logging.getLogger(__name__)

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL", "gemini-4-hydrogen"
)

GROQ_MODEL = os.getenv(
    "GROQ_MODEL", "openai/gpt-oss-20b"
)


def call_gemini(prompt, api_key):
    from google import genai
    from google.genai import types

    with genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=45000)
    ) as client:

        response = client.interactions.create(
            model=GEMINI_MODEL,
            input=prompt,
            store=False
        )

        return response.output_text


def call_groq(prompt, api_key):
    from openai import OpenAI

    with OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
        timeout=15.0,
        max_retries=0
    ) as client:

        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            reasoning_effort="low",
            max_completion_tokens=1200
        )

        return response.choices[0].message.content


def local_guidance(match):
    advice = [
        item["suggestion"]
        for item in match["evidence_map"]
        if item["suggestion"]
    ]

    return (
        match["explanation"] + "\n"
        + "\n".join(advice)
        + "\nHighlight only relevant experience that you actually have."
    )


def generate_guidance(match, allow_external_ai=False):
    attempts = []

    if allow_external_ai:
        prompt = build_guidance_prompt(match)

        providers = [
            (
                "gemini",
                GEMINI_MODEL,
                "GEMINI_API_KEY",
                call_gemini
            ),
            (
                "groq",
                GROQ_MODEL,
                "GROQ_API_KEY",
                call_groq
            )
        ]

        # Try the secondary AI provider if the primary fails.
        for name, model, key_name, call in providers:
            api_key = os.getenv(key_name, "").strip()

            if not api_key:
                attempts.append({
                    "provider": name,
                    "status": "not_configured"
                })
                continue

            try:
                result = call(prompt, api_key)

                if not isinstance(result, str) or not result.strip():
                    raise ValueError("Empty AI response")

                attempts.append({
                    "provider": name,
                    "status": "success"
                })

                return {
                    "provider": name,
                    "model": model,
                    "guidance": result.strip(),
                    "attempts": attempts,
                    "match_score": match["score"]
                }

            except Exception as error:

                logger.warning(
                    "%s failed: %s",
                    name,
                    type(error).__name__
                )

                attempts.append({
                    "provider": name,
                    "status": "failed",
                    "error_type": type(error).__name__
                })

    return {
        "provider": "rule-based",
        "model": None,
        "guidance": local_guidance(match),
        "attempts": attempts,
        "match_score": match["score"]
    }