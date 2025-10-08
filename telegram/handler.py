from aiogram import Router
from aiogram.types import Message
from aiogram.filters import CommandStart

from telegram.keyboard import

router = Router(name=__file__)

@router.message(CommandStart)
async def start(message: Message) -> None:
    await message.answer("hello",reply_markup=())