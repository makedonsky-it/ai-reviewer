import asyncio

from aiogram import Bot, Dispatcher, F
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import Message

from app.formatters import render_review_messages_html
from app.llm import get_llm_client
from app.llm.errors import LLMConfigurationError, LLMRequestError, LLMResponseError
from app.schemas import ReviewLevel
from app.services.code_review import CodeReviewService
from app.settings import settings


def build_dispatcher() -> Dispatcher:
    dispatcher = Dispatcher()

    @dispatcher.message(CommandStart())
    async def start(message: Message) -> None:
        await message.answer(
            "Привет. Пришли Python-код, и я сделаю AI-ревью: оценка, проблемы, улучшения и мини-задание."
        )

    @dispatcher.message(F.text)
    async def review_message(message: Message) -> None:
        code = (message.text or "").strip()

        if len(code) < 10:
            await message.answer("Пришли более содержательный фрагмент кода, хотя бы от 10 символов.")
            return

        await message.answer("Делаю ревью, это может занять несколько секунд.")

        try:
            service = CodeReviewService(get_llm_client())
            review = await service.review_code(code=code, level=ReviewLevel.junior)
            rendered_messages = render_review_messages_html(review)
        except LLMConfigurationError as exc:
            await message.answer(f"Ошибка конфигурации LLM: {exc}")
            return
        except (LLMRequestError, LLMResponseError) as exc:
            await message.answer(f"Не получилось получить корректный ответ от LLM: {exc}")
            return
        except Exception as exc:
            await message.answer(f"Внутренняя ошибка сервиса: {exc}")
            return

        for chunk in rendered_messages:
            await message.answer(chunk)

    return dispatcher


async def main() -> None:
    if not settings.telegram_bot_token:
        raise LLMConfigurationError("TELEGRAM_BOT_TOKEN is not set.")

    bot = Bot(token=settings.telegram_bot_token, default=bot_default())
    dispatcher = build_dispatcher()
    await dispatcher.start_polling(bot)


def bot_default():
    from aiogram.client.default import DefaultBotProperties

    return DefaultBotProperties(parse_mode=ParseMode.HTML)


if __name__ == "__main__":
    asyncio.run(main())
