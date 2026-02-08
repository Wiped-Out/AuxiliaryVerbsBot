from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from data.exercises import LANGUAGE_NAMES, VERB_NAMES, DIFFICULTY_NAMES
from utils.callback_data import LanguageCallback, VerbCallback, DifficultyCallback, BackCallback


def get_language_keyboard() -> InlineKeyboardMarkup:
    """Create keyboard for language selection."""
    builder = InlineKeyboardBuilder()

    for lang_code, lang_name in LANGUAGE_NAMES.items():
        builder.button(
            text=lang_name,
            callback_data=LanguageCallback(language=lang_code),
        )

    builder.adjust(2)
    return builder.as_markup()


def get_verb_keyboard(language: str) -> InlineKeyboardMarkup:
    """Create keyboard for verb selection based on language."""
    builder = InlineKeyboardBuilder()

    verbs = VERB_NAMES.get(language, {})
    for verb_code, verb_name in verbs.items():
        builder.button(
            text=verb_name,
            callback_data=VerbCallback(verb=verb_code),
        )

    # Add back button
    builder.button(
        text="⬅️ Назад",
        callback_data=BackCallback(to="language"),
    )

    builder.adjust(1)
    return builder.as_markup()


def get_difficulty_keyboard() -> InlineKeyboardMarkup:
    """Create keyboard for difficulty selection."""
    builder = InlineKeyboardBuilder()

    for diff_code, diff_name in DIFFICULTY_NAMES.items():
        builder.button(
            text=diff_name,
            callback_data=DifficultyCallback(level=diff_code),
        )

    # Add back button
    builder.button(
        text="⬅️ Назад",
        callback_data=BackCallback(to="verb"),
    )

    builder.adjust(1)
    return builder.as_markup()
