"""AI-enhanced outreach via Google GenAI for AeroMail Core.

Generates short, punchy cold email hooks using the gemini-2.5-flash model,
with graceful fallback to a static template if the API is unavailable.
"""

from __future__ import annotations

import os

from .config import GOOGLE_API_KEY, LOGGER

try:
    from google import genai

    _genai_available = True
except Exception:  # pragma: no cover - sdk may not be installed
    genai = None  # type: ignore[assignment]
    _genai_available = False

# Initialize the GenAI client using the GOOGLE_API_KEY environment variable.
# If the SDK is not installed or the API key is missing, the client will be
# None and the outreach generator will gracefully fall back to the static
# template.
try:
    client = (
        genai.Client(api_key=GOOGLE_API_KEY)
        if _genai_available and GOOGLE_API_KEY
        else None
    )  # type: ignore[call-arg]
except Exception as exc:  # pragma: no cover - depends on environment config
    LOGGER.warning("Failed to initialize GenAI client: %s", exc)
    client = None


def generate_gemini_outreach(name: str, industry: str = "Tech") -> str:
    """Generate a short, punchy 2-sentence cold email hook via Gemini.

    Calls the 'gemini-2.5-flash' model. If the API call fails, the SDK is
    unavailable, or there is no network, falls back to a static default
    template so the pipeline never crashes.
    """
    fallback = (
        f"Hi {name},\n\n"
        f"I see you're in {industry} and thought you'd be a great fit for what "
        f"we're building. I'd love to connect and explore working together.\n\n"
        "Best regards,\nThe AeroMail Team"
    )

    if client is None:
        LOGGER.warning("GenAI client unavailable; using static fallback template")
        return fallback

    prompt = (
        f"Write a short, punchy 2-sentence cold email hook for a lead named "
        f"{name} who works in the {industry} industry. Keep it professional, "
        f"friendly, and under 50 words. Do not include a sign-off."
    )

    try:
        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt,
        )
        text = getattr(response, "text", None) or str(response)
        if not text.strip():
            LOGGER.warning("Gemini returned empty response; using fallback")
            return fallback
        # Append a standard sign-off to complete the email
        return f"{text.strip()}\n\nBest regards,\nThe AeroMail Team"
    except Exception as exc:
        LOGGER.warning("GenAI API call failed: %s; using static fallback", exc)
        return fallback
