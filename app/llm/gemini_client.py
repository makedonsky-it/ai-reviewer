from google import genai

from app.llm.base import LLMClient
from app.llm.errors import LLMConfigurationError, LLMRequestError, LLMResponseError
from app.review_parser import ReviewParseError, parse_review_payload
from app.schemas import CodeReviewResult
from app.settings import settings


class GeminiLLMClient(LLMClient):
    provider_name = "gemini"

    def __init__(self) -> None:
        if not settings.gemini_api_key:
            raise LLMConfigurationError("GEMINI_API_KEY is not set.")

        self.model_name = settings.gemini_model
        self.client = genai.Client(api_key=settings.gemini_api_key)

    async def review(self, prompt: str) -> CodeReviewResult:
        try:
            response = await self.client.aio.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
        except Exception as exc:
            raise LLMRequestError(f"Gemini request failed: {exc}") from exc

        raw_text = (response.text or "").strip()
        if not raw_text:
            raise LLMResponseError("Gemini returned an empty response.")

        try:
            return parse_review_payload(raw_text)
        except ReviewParseError as exc:
            raise LLMResponseError(f"Gemini returned invalid review data: {exc}") from exc
