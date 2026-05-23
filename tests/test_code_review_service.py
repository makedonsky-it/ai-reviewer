import unittest

from app.llm.base import LLMClient
from app.schemas import CodeReviewResult, ReviewLevel
from app.services.code_review import CodeReviewService


class DummyClient(LLMClient):
    provider_name = "dummy"
    model_name = "dummy-model"

    async def review(self, prompt: str) -> CodeReviewResult:
        self.last_prompt = prompt
        return CodeReviewResult(
            summary="Код рабочий, но слишком примитивный.",
            positives=["Функция короткая и понятная."],
            issues=[],
            improved_code="def add(a: int, b: int) -> int:\n    return a + b",
            junior_explanation="Аннотации помогают понять контракт функции.",
            practice_task="Добавь проверку типов и тесты.",
        )


class CodeReviewServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_review_code_builds_prompt_and_returns_result(self) -> None:
        client = DummyClient()
        service = CodeReviewService(client)

        result = await service.review_code("def add(a, b): return a + b", ReviewLevel.junior)

        self.assertIn("Ты опытный Python backend-ментор.", client.last_prompt)
        self.assertIn("def add(a, b): return a + b", client.last_prompt)
        self.assertEqual(result.summary, "Код рабочий, но слишком примитивный.")
