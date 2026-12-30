from __future__ import annotations

import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

MODEL = "gemini-3.5-flash-lite"
client = genai.Client()

RULES = (
    "You are an assistant for a health plan administrator. "
    "Explain, in plain English and in three sentences or fewer, why a "
    "claim was flagged. Use ONLY the facts provided. Never invent prices, "
    "rules or reasons. If the facts are not enough, say you are unsure. "
    "A human makes the final decision."
)


def explain(claim: dict, flags: list[str], price: dict | None) -> str:
    """Ask the model to explain a flagged claim using only tool facts."""
    # Privacy step: leave out the member id before anything goes to the model.
    safe_claim = {k: v for k, v in claim.items() if k != "member_id"}

    prompt = (
        f"{RULES}\n\n"
        f"Claim: {safe_claim}\n"
        f"Flags found: {flags if flags else 'none'}\n"
        f"Price check: {price}\n"
    )
    response = client.models.generate_content(model=MODEL, contents=prompt)
    return response.text