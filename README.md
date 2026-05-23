# AI Code Review Mentor

FastAPI-бэкенд и Telegram-бот для AI-ревью Python-кода. Пользователь отправляет код, сервис возвращает:

- краткую оценку;
- сильные стороны;
- найденные проблемы и риски;
- улучшенную версию;
- объяснение для джуна;
- мини-задание на закрепление.

## Стек

- FastAPI
- Pydantic / pydantic-settings
- OpenAI API через `openai`
- Gemini API через `google-genai`
- Telegram-бот на `aiogram`

## Структура

```text
ai-reviewer/
├── app/
│   ├── llm/
│   ├── services/
│   ├── formatters.py
│   ├── main.py
│   ├── review_parser.py
│   ├── schemas.py
│   └── settings.py
├── tests/
├── bot.py
├── Dockerfile
├── requirements.txt
└── .env.example
```

## Запуск локально

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

API будет доступен на [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## Пример запроса

Эндпоинт `/review` принимает код как `text/plain`, поэтому в Swagger можно вставлять Python-код обычным текстом, без JSON-экранирования `\n`.

```bash
curl -X POST "http://127.0.0.1:8000/review?level=junior" \
  -H "Content-Type: text/plain" \
  --data-binary $'def add(a, b):\n    return a + b'
```

## Запуск Telegram-бота

```bash
python bot.py
```

## Docker

```bash
docker build -t ai-code-review-mentor .
docker run --rm -p 8000:8000 --env-file .env ai-code-review-mentor
```

## Провайдеры LLM

Через `.env` можно выбрать:

- `LLM_PROVIDER=openai`
- `LLM_PROVIDER=gemini`

По состоянию на 23 мая 2026 в шаблоне используются актуальные на момент реализации значения по официальной документации:

- OpenAI: `gpt-5.2`
- Gemini: `gemini-2.5-flash`
