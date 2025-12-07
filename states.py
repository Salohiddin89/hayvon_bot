from aiogram.fsm.state import State, StatesGroup


class SellPetState(StatesGroup):
    type = State()
    name = State()
    age = State()
    breed = State()
    price = State()
    photo = State()
    username = State()
    phone = State()
    confirm = State()


class BuyPetState(StatesGroup):
    type = State()
    min_price = State()
    max_price = State()
    show = State()
