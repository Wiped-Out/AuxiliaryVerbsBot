import json
from pathlib import Path
from typing import TypedDict


class Exercise(TypedDict):
    id: int
    sentence: str
    translation: str
    correct: str
    options: list[str]


# Path to exercises directory
EXERCISES_DIR = Path(__file__).parent / "exercises"

# Cache for loaded exercises
_exercises_cache: dict[str, dict[str, dict[str, list[Exercise]]]] | None = None


def _load_exercises() -> dict[str, dict[str, dict[str, list[Exercise]]]]:
    """Load all exercises from JSON files."""
    exercises: dict[str, dict[str, dict[str, list[Exercise]]]] = {
        "en": {
            "to_be": {},
            "have": {},
        },
        "de": {
            "sein": {},
            "haben": {},
        },
    }

    # Mapping of file names to language/verb/difficulty
    file_mapping = {
        "en_to_be_beginner.json": ("en", "to_be", "beginner"),
        "en_to_be_intermediate.json": ("en", "to_be", "intermediate"),
        "en_to_be_advanced.json": ("en", "to_be", "advanced"),
        "en_have_beginner.json": ("en", "have", "beginner"),
        "en_have_intermediate.json": ("en", "have", "intermediate"),
        "en_have_advanced.json": ("en", "have", "advanced"),
        "de_sein_beginner.json": ("de", "sein", "beginner"),
        "de_sein_intermediate.json": ("de", "sein", "intermediate"),
        "de_sein_advanced.json": ("de", "sein", "advanced"),
        "de_haben_beginner.json": ("de", "haben", "beginner"),
        "de_haben_intermediate.json": ("de", "haben", "intermediate"),
        "de_haben_advanced.json": ("de", "haben", "advanced"),
    }

    for filename, (lang, verb, difficulty) in file_mapping.items():
        file_path = EXERCISES_DIR / filename
        if file_path.exists():
            with open(file_path, "r", encoding="utf-8") as f:
                exercises[lang][verb][difficulty] = json.load(f)
        else:
            # If file doesn't exist, use empty list
            exercises[lang][verb][difficulty] = []

    return exercises


def get_all_exercises() -> dict[str, dict[str, dict[str, list[Exercise]]]]:
    """Get all exercises (cached)."""
    global _exercises_cache
    if _exercises_cache is None:
        _exercises_cache = _load_exercises()
    return _exercises_cache


# For backward compatibility
EXERCISES = get_all_exercises()

VERB_NAMES = {
    "en": {
        "to_be": "to be (am/is/are/was/were)",
        "have": "have (have/has/had)",
    },
    "de": {
        "sein": "sein (bin/bist/ist/sind/seid)",
        "haben": "haben (habe/hast/hat/haben/habt)",
    },
}

LANGUAGE_NAMES = {
    "en": "English 🇬🇧",
    "de": "Deutsch 🇩🇪",
}

DIFFICULTY_NAMES = {
    "beginner": "Начальный 🌱",
    "intermediate": "Средний 📚",
    "advanced": "Продвинутый 🎓",
}


def get_exercises(language: str, verb: str, difficulty: str) -> list[Exercise]:
    """Get exercises for given language, verb and difficulty level."""
    all_exercises = get_all_exercises()
    return all_exercises.get(language, {}).get(verb, {}).get(difficulty, [])
