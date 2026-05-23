from openai import AsyncOpenAI

from app.llm.base import LLMClient
from app.llm.errors import LLMConfigurationError, LLMRequestError, LLMResponseError
from app.review_parser import ReviewParseError, parse_review_payload
from app.schemas import CodeReviewResult
from app.settings import settings


class OpenAILLMClient(LLMClient):
    provider_name = "openai"

    def __init__(self) -> None:
        if not settings.openai_api_key:
            raise LLMConfigurationError("OPENAI_API_KEY is not set.")

        self.model_name = settings.openai_model
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)

    async def review(self, prompt: str) -> CodeReviewResult:
        try:
            response = await self.client.responses.create(
                model=self.model_name,
                input=prompt,
            )
        except Exception as exc:
            raise LLMRequestError(f"OpenAI request failed: {exc}") from exc

        raw_text = (response.output_text or "").strip()
        if not raw_text:
            raise LLMResponseError("OpenAI returned an empty response.")

        try:
            return parse_review_payload(raw_text)
        except ReviewParseError as exc:
            raise LLMResponseError(f"OpenAI returned invalid review data: {exc}") from exc
