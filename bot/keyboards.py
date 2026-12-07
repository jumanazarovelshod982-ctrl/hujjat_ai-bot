from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def main_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📝 Ariza yaratish"), KeyboardButton(text="📄 CV yaratish")],
            [KeyboardButton(text="🌐 Tarjima"), KeyboardButton(text="📷 Rasmdan matn")],
            [KeyboardButton(text="📕 PDF matni"), KeyboardButton(text="🔎 Hujjat tahlili")],
            [KeyboardButton(text="👤 Profil"), KeyboardButton(text="⭐ Premium")],
            [KeyboardButton(text="ℹ️ Yordam")]
        ],
        resize_keyboard=True,
        input_field_placeholder="Kerakli xizmatni tanlang..."
    )
