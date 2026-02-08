from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from utils.callback_data import AnswerCallback, TranslationCallback, BackCallback


def get_exercise_keyboard(
    options: list[str],
    correct: str,
    exercise_id: int,
) -> InlineKeyboardMarkup:
    """Create keyboard with answer options for an exercise."""
    builder = InlineKeyboardBuilder()

    # Add answer options
    for option in options:
        builder.button(
            text=option,
            callback_data=AnswerCallback(
                answer=option,
                correct=correct,
                exercise_id=exercise_id,
            ),
        )

    # Add translation button
    builder.button(
        text="💬 Показать перевод",
        callback_data=TranslationCallback(exercise_id=exercise_id),
    )

    # Add exit button
    builder.button(
        text="🚪 Выйти",
        callback_data=BackCallback(to="difficulty"),
    )

    # Adjust layout: 2 buttons per row for answers, then translation and exit buttons
    # If we have 4 options + 1 translation + 1 exit = 6 total
    # We want: row1=2, row2=2, row3=2 (translation and exit side by side)
    builder.adjust(2, 2, 2)

    return builder.as_markup()
