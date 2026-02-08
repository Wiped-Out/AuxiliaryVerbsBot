from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from states.training import TrainingStates
from keyboards.menu import get_language_keyboard

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext) -> None:
    """Handle /start command."""
    await state.clear()

    await message.answer(
        "Добро пожаловать в бот для тренировки вспомогательных глаголов!\n\n"
        "Этот бот поможет вам практиковать вспомогательные глаголы в английском и немецком языках.\n\n"
        "Выберите язык для начала:",
        reply_markup=get_language_keyboard(),
    )

    await state.set_state(TrainingStates.choosing_language)
