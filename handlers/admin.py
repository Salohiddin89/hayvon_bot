from aiogram import Router, types
from aiogram.filters import Command

router = Router()


@router.message(Command("admin"))
async def admin_panel(msg: types.Message):
    await msg.answer(
        "🔐 Admin paneliga xush kelibsiz!\nHozircha bu bo‘limda hech narsa yo‘q."
    )
