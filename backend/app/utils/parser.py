import json
import re


def parse_json_response(raw_response: str) -> dict:
    cleaned_response = raw_response.strip()

    try:
        return json.loads(cleaned_response)
    except json.JSONDecodeError:
        pass

    fenced_match = re.search(r"```json\s*(\{.*?\}|\[.*?\])\s*```", cleaned_response, re.DOTALL)
    if fenced_match:
        return json.loads(fenced_match.group(1))

    json_match = re.search(r"(\{.*\}|\[.*\])", cleaned_response, re.DOTALL)
    if json_match:
        return json.loads(json_match.group(1))

    raise ValueError(f"Unable to parse JSON response: {raw_response}")


def coerce_to_text(value, default: str = "") -> str:
    if value is None:
        return default

    if isinstance(value, str):
        return value.strip()

    if isinstance(value, (int, float, bool)):
        return str(value).strip()

    if isinstance(value, list):
        parts = [coerce_to_text(item) for item in value]
        return ", ".join([part for part in parts if part]).strip()

    if isinstance(value, dict):
        parts = [coerce_to_text(item) for item in value.values()]
        return ", ".join([part for part in parts if part]).strip()

    return str(value).strip()
