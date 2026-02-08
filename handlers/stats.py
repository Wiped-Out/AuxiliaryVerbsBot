from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from data.exercises import LANGUAGE_NAMES, VERB_NAMES, DIFFICULTY_NAMES

router = Router()


@router.message(Command("stats"))
async def cmd_stats(message: Message, state: FSMContext) -> None:
    """Show current training statistics."""
    data = await state.get_data()

    correct = data.get("correct_count", 0)
    wrong = data.get("wrong_count", 0)
    total = correct + wrong

    if total == 0:
        await message.answer(
            "Статистика пока отсутствует.\n\n"
            "Используйте /start чтобы начать тренировку."
        )
        return

    language = data.get("language", "")
    verb = data.get("verb", "")
    difficulty = data.get("difficulty", "")

    lang_name = LANGUAGE_NAMES.get(language, language)
    verb_name = VERB_NAMES.get(language, {}).get(verb, verb)
    diff_name = DIFFICULTY_NAMES.get(difficulty, difficulty)

    accuracy = correct / total * 100 if total > 0 else 0

    await message.answer(
        f"Статистика текущей сессии\n\n"
        f"Язык: {lang_name}\n"
        f"Глагол: {verb_name}\n"
        f"Сложность: {diff_name}\n\n"
        f"Правильно: {correct}\n"
        f"Неправильно: {wrong}\n"
        f"Всего: {total}\n"
        f"Точность: {accuracy:.1f}%"
    )


@router.message(Command("reset"))
async def cmd_reset(message: Message, state: FSMContext) -> None:
    """Reset training statistics and state."""
    await state.clear()
    await message.answer(
        "Статистика сброшена.\n\n"
        "Используйте /start чтобы начать новую тренировку."
    )
