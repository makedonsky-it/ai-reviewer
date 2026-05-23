import unittest

from app.review_parser import ReviewParseError, parse_review_payload


class ReviewParserTests(unittest.TestCase):
    def test_parse_review_payload_from_fenced_json(self) -> None:
        raw = """```json
{
  "summary": "Есть что улучшить.",
  "positives": ["Логика читается быстро."],
  "issues": [
    {
      "title": "Нет аннотаций типов",
      "severity": "medium",
      "details": "Без типов сложнее понять ожидаемые данные.",
      "recommendation": "Добавь type hints."
    }
  ],
  "improved_code": "def add(a: int, b: int) -> int:\\n    return a + b",
  "junior_explanation": "Type hints помогают быстрее читать и проверять код.",
  "practice_task": "Добавь еще функцию subtract с аннотациями."
}
```"""

        result = parse_review_payload(raw)

        self.assertEqual(result.issues[0].severity.value, "medium")
        self.assertIn("def add", result.improved_code)

    def test_parse_review_payload_raises_on_invalid_json(self) -> None:
        with self.assertRaises(ReviewParseError):
            parse_review_payload("not a json payload")
