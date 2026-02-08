from aiogram.filters.callback_data import CallbackData


class LanguageCallback(CallbackData, prefix="lang"):
    language: str  # "en" or "de"


class VerbCallback(CallbackData, prefix="verb"):
    verb: str  # "to_be", "have", "sein", "haben"


class DifficultyCallback(CallbackData, prefix="diff"):
    level: str  # "beginner", "intermediate", "advanced"


class AnswerCallback(CallbackData, prefix="ans"):
    answer: str
    correct: str
    exercise_id: int


class TranslationCallback(CallbackData, prefix="trans"):
    exercise_id: int


class BackCallback(CallbackData, prefix="back"):
    to: str  # "language", "verb", "difficulty"


class MenuCallback(CallbackData, prefix="menu"):
    action: str  # "start"
