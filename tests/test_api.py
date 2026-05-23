import unittest

from fastapi.testclient import TestClient

from app.main import app, get_code_review_service
from app.schemas import CodeReviewResult
from app.services.code_review import CodeReviewService


class StubCodeReviewService(CodeReviewService):
    def __init__(self) -> None:
        self.last_code = None
        self.last_level = None

    async def review_code(self, code: str, level):  # type: ignore[override]
        self.last_code = code
        self.last_level = level
        return CodeReviewResult(
            summary="Нормальный старт, но код можно усилить.",
            positives=["Код короткий и понятный."],
            issues=[],
            improved_code="def add(a: int, b: int) -> int:\n    return a + b",
            junior_explanation="Аннотации типов помогают быстрее понимать код.",
            practice_task="Добавь функцию multiply с type hints.",
        )


class ApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.stub_service = StubCodeReviewService()
        app.dependency_overrides[get_code_review_service] = lambda: self.stub_service
        self.client = TestClient(app)

    def tearDown(self) -> None:
        app.dependency_overrides.clear()

    def test_review_accepts_plain_text_body(self) -> None:
        response = self.client.post(
            "/review?level=junior",
            content="def add(a, b):\n    return a + b",
            headers={"Content-Type": "text/plain"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.stub_service.last_code, "def add(a, b):\n    return a + b")
        self.assertEqual(self.stub_service.last_level.value, "junior")

    def test_openapi_declares_text_plain_request_body(self) -> None:
        schema = self.client.get("/openapi.json").json()
        request_body = schema["paths"]["/review"]["post"]["requestBody"]["content"]

        self.assertIn("text/plain", request_body)
