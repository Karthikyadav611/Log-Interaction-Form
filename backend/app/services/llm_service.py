import json
import re

from groq import Groq

from app.core.config import settings


def _build_client() -> Groq:
    api_key = settings.groq_api_key.strip()
    if not api_key:
        raise ValueError("GROQ_API_KEY is missing. Add it to backend/.env and restart the API.")
    return Groq(api_key=api_key)


def call_groq_llm(prompt: str, system_prompt: str | None = None, temperature: float = 0.1) -> str:
    client = _build_client()

    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})

    messages.append({"role": "user", "content": prompt})

    completion = client.chat.completions.create(
        model=settings.groq_model,
        messages=messages,
        temperature=temperature,
    )

    return completion.choices[0].message.content or ""


def call_groq_json(prompt: str, system_prompt: str | None = None) -> dict:
    raw = call_groq_llm(prompt, system_prompt, temperature=0)

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # fallback: extract JSON from messy response
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            return json.loads(match.group())

        raise ValueError(f"Invalid JSON from LLM: {raw}")
