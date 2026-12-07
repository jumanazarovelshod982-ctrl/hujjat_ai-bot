from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from bot.config import ADMIN_IDS
from bot.database import stats, grant_premium

router = Router()

@router.message(Command("admin"))
async def admin_panel(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return
    users, premium = await stats()
    await message.answer(
        f"🛠 <b>Admin panel</b>\n\n"
        f"Jami foydalanuvchilar: {users}\n"
        f"Premium foydalanuvchilar: {premium}\n\n"
        f"Premium berish: /premium USER_ID KUN"
    )

@router.message(Command("premium"))
async def premium_command(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return
    parts = (message.text or "").split()
    if len(parts) != 3 or not parts[1].isdigit() or not parts[2].isdigit():
        await message.answer("Foydalanish: /premium USER_ID KUN")
        return
    user_id, days = int(parts[1]), int(parts[2])
    if days < 1 or days > 3650:
        await message.answer("Kun 1 dan 3650 gacha bo'lishi kerak.")
        return
    await grant_premium(user_id, days)
    await message.answer(f"✅ {user_id} foydalanuvchiga {days} kun Premium berildi.")
