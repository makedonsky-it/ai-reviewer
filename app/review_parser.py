import json
import re

from app.schemas import CodeReviewResult


class ReviewParseError(ValueError):
    """Raised when the LLM response cannot be parsed into a review payload."""


def parse_review_payload(raw_text: str) -> CodeReviewResult:
    payload = _extract_json_payload(raw_text)

    try:
        parsed = json.loads(payload)
    except json.JSONDecodeError as exc:
        raise ReviewParseError("LLM returned invalid JSON.") from exc

    try:
        return CodeReviewResult.model_validate(parsed)
    except Exception as exc:
        raise ReviewParseError("LLM JSON does not match the review schema.") from exc


def _extract_json_payload(raw_text: str) -> str:
    content = raw_text.strip()

    fenced_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", content, re.DOTALL)
    if fenced_match:
        return fenced_match.group(1)

    start = content.find("{")
    end = content.rfind("}")
    if start == -1 or end == -1 or start >= end:
        raise ReviewParseError("LLM response does not contain a JSON object.")

    return content[start : end + 1]
