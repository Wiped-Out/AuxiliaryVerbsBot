from aiogram.fsm.state import State, StatesGroup


class TrainingStates(StatesGroup):
    choosing_language = State()
    choosing_verb = State()
    choosing_difficulty = State()
    in_training = State()
