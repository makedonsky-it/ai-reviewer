import unittest

from app.formatters import render_review_messages_html, render_review_text
from app.schemas import CodeReviewResult, IssueSeverity, ReviewIssue


class FormatterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.review = CodeReviewResult(
            summary="Есть несколько проблем, но код можно быстро поправить.",
            positives=["Функция короткая и читается без лишнего шума."],
            issues=[
                ReviewIssue(
                    title="Нет аннотаций типов",
                    severity=IssueSeverity.medium,
                    details="Неочевидно, какие значения ожидаются на входе.",
                    recommendation="Добавь type hints к аргументам и return value.",
                )
            ],
            improved_code="def add(a: int, b: int) -> int:\n    return a + b",
            junior_explanation="Аннотации типов помогают быстрее понять контракт функции.",
            practice_task="Добавь функцию subtract с такими же аннотациями.",
        )

    def test_render_review_text_uses_enum_value(self) -> None:
        rendered = render_review_text(self.review)
        self.assertIn("[medium]", rendered)
        self.assertNotIn("IssueSeverity.medium", rendered)

    def test_render_review_messages_html_contains_safe_markup(self) -> None:
        review = self.review.model_copy(
            update={
                "improved_code": "if a < b:\n    return a & b",
                "junior_explanation": "Символы < и & должны быть экранированы.",
            }
        )

        messages = render_review_messages_html(review)
        joined = "\n".join(messages)

        self.assertIn("<b>1. Краткая оценка</b>", joined)
        self.assertIn("<pre>if a &lt; b:\n    return a &amp; b</pre>", joined)
        self.assertIn("экранированы.", joined)
