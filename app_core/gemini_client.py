import os
import time
from typing import Optional

from google import genai
from google.genai import types

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
MODELS = [
    "gemini-2.5-flash",
    "gemini-2.0-flash-lite",
    "gemini-2.0-flash-001",
    "gemini-flash-latest",
]


def call_gemini(prompt: str, temperature: float = 0.35, max_tokens: int = 4096) -> str:
    api_key = os.getenv("GEMINI_API_KEY", GEMINI_API_KEY)
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY missing. Add it in .env file or Streamlit secrets.")

    client = genai.Client(api_key=api_key)
    last_error: Optional[Exception] = None

    for model in MODELS:
        for attempt in range(3):
            try:
                res = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=temperature,
                        max_output_tokens=max_tokens,
                    ),
                )
                return res.text or ""
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                err = str(exc)
                if any(x in err for x in ["429", "RESOURCE_EXHAUSTED", "503", "UNAVAILABLE"]):
                    time.sleep(2 ** attempt)
                    continue
                if any(x in err for x in ["404", "MODEL_NOT_FOUND", "not found"]):
                    break
                raise RuntimeError(f"Gemini error: {err[:300]}")

    raise RuntimeError(f"Gemini unavailable: {str(last_error)[:300]}")
