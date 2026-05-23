from app.llm.base import LLMClient
from app.schemas import CodeReviewResult, ReviewLevel


class CodeReviewService:
    def __init__(self, llm_client: LLMClient) -> None:
        self.llm_client = llm_client

    async def review_code(self, code: str, level: ReviewLevel) -> CodeReviewResult:
        prompt = self._build_prompt(code=code, level=level)
        return await self.llm_client.review(prompt)

    def _build_prompt(self, code: str, level: ReviewLevel) -> str:
        return f"""
Ты опытный Python backend-ментор.

Сделай ревью кода для разработчика уровня: {level.value}.

Верни только JSON-объект без markdown и без дополнительных пояснений вне JSON.

Строгая схема ответа:
{{
  "summary": "краткая оценка кода",
  "positives": ["сильная сторона 1", "сильная сторона 2"],
  "issues": [
    {{
      "title": "краткое название проблемы",
      "severity": "low | medium | high",
      "details": "что не так и почему это важно",
      "recommendation": "как исправить или улучшить"
    }}
  ],
  "improved_code": "улучшенная версия кода, только код, без ```",
  "junior_explanation": "объяснение простыми словами для джуна",
  "practice_task": "небольшое задание на закрепление"
}}

Правила:
- Не придирайся ради придирок.
- Объясняй конкретно и по делу.
- Не выдумывай контекст, которого нет.
- Если код неполный, прямо скажи это в summary или issues.
- Сохраняй русский язык во всех текстовых полях.
- improved_code должен содержать только код на Python, без markdown-ограждений.

Код для ревью:
```python
{code}
```
""".strip()
