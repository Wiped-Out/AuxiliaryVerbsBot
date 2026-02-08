import random
from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext

from states.training import TrainingStates
from keyboards.menu import get_verb_keyboard, get_difficulty_keyboard, get_language_keyboard
from keyboards.exercise import get_exercise_keyboard
from aiogram.utils.keyboard import InlineKeyboardBuilder
from utils.callback_data import LanguageCallback, VerbCallback, DifficultyCallback, AnswerCallback, TranslationCallback, BackCallback, MenuCallback
from data.exercises import get_exercises, LANGUAGE_NAMES, VERB_NAMES, DIFFICULTY_NAMES

router = Router()


@router.callback_query(LanguageCallback.filter(), TrainingStates.choosing_language)
async def process_language_selection(
    callback: CallbackQuery,
    callback_data: LanguageCallback,
    state: FSMContext,
) -> None:
    """Handle language selection."""
    language = callback_data.language
    await state.update_data(language=language)

    lang_name = LANGUAGE_NAMES.get(language, language)
    await callback.message.edit_text(
        f"Язык: {lang_name}\n\nТеперь выберите глагол для практики:",
        reply_markup=get_verb_keyboard(language),
    )

    await state.set_state(TrainingStates.choosing_verb)
    await callback.answer()


@router.callback_query(VerbCallback.filter(), TrainingStates.choosing_verb)
async def process_verb_selection(
    callback: CallbackQuery,
    callback_data: VerbCallback,
    state: FSMContext,
) -> None:
    """Handle verb selection."""
    verb = callback_data.verb
    await state.update_data(verb=verb)

    data = await state.get_data()
    language = data.get("language", "en")
    verb_name = VERB_NAMES.get(language, {}).get(verb, verb)

    await callback.message.edit_text(
        f"Глагол: {verb_name}\n\nВыберите уровень сложности:",
        reply_markup=get_difficulty_keyboard(),
    )

    await state.set_state(TrainingStates.choosing_difficulty)
    await callback.answer()


@router.callback_query(DifficultyCallback.filter(), TrainingStates.choosing_difficulty)
async def process_difficulty_selection(
    callback: CallbackQuery,
    callback_data: DifficultyCallback,
    state: FSMContext,
) -> None:
    """Handle difficulty selection and start training."""
    difficulty = callback_data.level
    await state.update_data(
        difficulty=difficulty,
        correct_count=0,
        wrong_count=0,
        used_exercises=[],
    )

    await state.set_state(TrainingStates.in_training)
    await callback.answer()

    await send_next_exercise(callback, state)


async def send_next_exercise(callback: CallbackQuery, state: FSMContext) -> None:
    """Send the next exercise to the user."""
    data = await state.get_data()
    language = data.get("language")
    verb = data.get("verb")
    difficulty = data.get("difficulty")
    used_exercises = data.get("used_exercises", [])

    exercises = get_exercises(language, verb, difficulty)
    available = [ex for ex in exercises if ex["id"] not in used_exercises]

    if not available:
        correct = data.get("correct_count", 0)
        wrong = data.get("wrong_count", 0)
        total = correct + wrong

        # Create keyboard with "Start again" button
        builder = InlineKeyboardBuilder()
        builder.button(
            text="🔄 Начать заново",
            callback_data=MenuCallback(action="start"),
        )

        await callback.message.edit_text(
            f"Тренировка завершена!\n\n"
            f"Результаты:\n"
            f"Правильно: {correct}/{total}\n"
            f"Неправильно: {wrong}/{total}\n"
            f"Точность: {correct / total * 100:.1f}%",
            reply_markup=builder.as_markup(),
        )
        await state.clear()
        return

    exercise = random.choice(available)
    used_exercises.append(exercise["id"])
    await state.update_data(used_exercises=used_exercises, current_exercise_id=exercise["id"])

    options = exercise["options"].copy()
    random.shuffle(options)

    progress = len(used_exercises)
    total_exercises = len(exercises)

    await callback.message.edit_text(
        f"Вопрос {progress}/{total_exercises}\n\n"
        f"{exercise['sentence']}\n\n"
        f"Выберите правильную форму:",
        reply_markup=get_exercise_keyboard(options, exercise["correct"], exercise["id"]),
    )


@router.callback_query(TranslationCallback.filter(), TrainingStates.in_training)
async def show_translation(
    callback: CallbackQuery,
    callback_data: TranslationCallback,
    state: FSMContext,
) -> None:
    """Show translation for the current exercise."""
    data = await state.get_data()
    current_id = data.get("current_exercise_id")

    if callback_data.exercise_id != current_id:
        await callback.answer("Этот вопрос устарел.", show_alert=True)
        return

    language = data.get("language")
    verb = data.get("verb")
    difficulty = data.get("difficulty")

    exercises = get_exercises(language, verb, difficulty)
    exercise = next((ex for ex in exercises if ex["id"] == callback_data.exercise_id), None)

    if exercise:
        await callback.answer(exercise["translation"], show_alert=True)
    else:
        await callback.answer("Перевод не найден.", show_alert=True)


@router.callback_query(AnswerCallback.filter(), TrainingStates.in_training)
async def process_answer(
    callback: CallbackQuery,
    callback_data: AnswerCallback,
    state: FSMContext,
) -> None:
    """Handle user's answer."""
    data = await state.get_data()
    current_id = data.get("current_exercise_id")

    if callback_data.exercise_id != current_id:
        await callback.answer("Этот вопрос устарел.", show_alert=True)
        return

    is_correct = callback_data.answer == callback_data.correct

    if is_correct:
        new_correct = data.get("correct_count", 0) + 1
        await state.update_data(correct_count=new_correct)
        await callback.answer("Правильно! ✓", show_alert=False)
    else:
        new_wrong = data.get("wrong_count", 0) + 1
        await state.update_data(wrong_count=new_wrong)
        await callback.answer(f"Неправильно! Правильный ответ: {callback_data.correct}", show_alert=True)

    await send_next_exercise(callback, state)


@router.callback_query(BackCallback.filter())
async def process_back_button(
    callback: CallbackQuery,
    callback_data: BackCallback,
    state: FSMContext,
) -> None:
    """Handle back button press."""
    data = await state.get_data()

    if callback_data.to == "language":
        # Go back to language selection
        await callback.message.edit_text(
            "Выберите язык для начала:",
            reply_markup=get_language_keyboard(),
        )
        await state.set_state(TrainingStates.choosing_language)

    elif callback_data.to == "verb":
        # Go back to verb selection
        language = data.get("language", "en")
        lang_name = LANGUAGE_NAMES.get(language, language)
        await callback.message.edit_text(
            f"Язык: {lang_name}\n\nТеперь выберите глагол для практики:",
            reply_markup=get_verb_keyboard(language),
        )
        await state.set_state(TrainingStates.choosing_verb)

    elif callback_data.to == "difficulty":
        # Go back to difficulty selection (exit from training)
        language = data.get("language", "en")
        verb = data.get("verb", "")
        verb_name = VERB_NAMES.get(language, {}).get(verb, verb)

        # Reset training stats
        await state.update_data(
            correct_count=0,
            wrong_count=0,
            used_exercises=[],
        )

        await callback.message.edit_text(
            f"Глагол: {verb_name}\n\nВыберите уровень сложности:",
            reply_markup=get_difficulty_keyboard(),
        )
        await state.set_state(TrainingStates.choosing_difficulty)

    await callback.answer()


@router.callback_query(MenuCallback.filter())
async def process_menu_button(
    callback: CallbackQuery,
    callback_data: MenuCallback,
    state: FSMContext,
) -> None:
    """Handle menu button press."""
    if callback_data.action == "start":
        await state.clear()
        await callback.message.edit_text(
            "Добро пожаловать в бот для тренировки вспомогательных глаголов!\n\n"
            "Этот бот поможет вам практиковать вспомогательные глаголы в английском и немецком языках.\n\n"
            "Выберите язык для начала:",
            reply_markup=get_language_keyboard(),
        )
        await state.set_state(TrainingStates.choosing_language)
        await callback.answer()
