from abc import ABC, abstractmethod

from app.schemas import CodeReviewResult


class LLMClient(ABC):
    provider_name: str
    model_name: str

    @abstractmethod
    async def review(self, prompt: str) -> CodeReviewResult:
        raise NotImplementedError
