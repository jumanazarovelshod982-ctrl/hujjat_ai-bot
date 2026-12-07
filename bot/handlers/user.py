from aiogram import Router, F
from aiogram.types import Message, BufferedInputFile
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from bot.keyboards import main_menu
from bot.database import register_user, use_quota, is_premium
from bot.config import FREE_DAILY_LIMIT
from bot.services.ai import make_application, make_cv, translate_text, explain_document
from bot.services.documents import pdf_text, image_to_jpeg, make_docx

router = Router()

class Work(StatesGroup):
    application = State()
    cv = State()
    translate = State()
    analyze = State()

async def allowed(message: Message):
    ok, left = await use_quota(message.from_user.id, FREE_DAILY_LIMIT)
    if not ok:
        await message.answer(
            f"Bugungi bepul limit ({FREE_DAILY_LIMIT} ta so'rov) tugadi. "
            "Premium haqida ma'lumot olish uchun ⭐ Premium tugmasini bosing."
        )
        return False
    return True

@router.message(F.text == "/start")
async def start(message: Message, state: FSMContext):
    await state.clear()
    await register_user(message.from_user.id, message.from_user.full_name)
    await message.answer(
        "Assalomu alaykum! 👋\\n\\n"
        "<b>Hujjat AI</b> botiga xush kelibsiz. Bu versiya AI va OpenAI API ishlatmaydi.\\n"
        "Ariza/CV shablonlari, PDF matnini ajratish va oddiy offline yordam mavjud.",
        reply_markup=main_menu()
    )

@router.message(F.text == "📝 Ariza yaratish")
async def application_start(message: Message, state: FSMContext):
    await state.set_state(Work.application)
    await message.answer("Ariza mavzusi, kimga yozilishi, ism-familiya va sababni yuboring. Har birini alohida qatorda yozishingiz mumkin.")

@router.message(Work.application)
async def application_make(message: Message, state: FSMContext):
    if not await allowed(message): return
    await state.clear()
    result = make_application(message.text or "")
    await send_result(message, result, "ariza")

@router.message(F.text == "📄 CV yaratish")
async def cv_start(message: Message, state: FSMContext):
    await state.set_state(Work.cv)
    await message.answer("Ma'lumotlarni yuboring: ism-familiya, telefon/email (ixtiyoriy), ta'lim, tajriba, ko'nikmalar va maqsad.")

@router.message(Work.cv)
async def cv_make(message: Message, state: FSMContext):
    if not await allowed(message): return
    await state.clear()
    result = make_cv(message.text or "")
    await send_result(message, result, "cv")

@router.message(F.text == "🌐 Tarjima")
async def translate_start(message: Message, state: FSMContext):
    await state.set_state(Work.translate)
    await message.answer("Offline kichik lug'at ishlaydi. Masalan: Rus tiliga: Salom. To'liq matn tarjimasi uchun tashqi tarjima xizmati kerak.")

@router.message(Work.translate)
async def translate_make(message: Message, state: FSMContext):
    if not await allowed(message): return
    await state.clear()
    await message.answer(translate_text(message.text or ""))

@router.message(F.text == "🔎 Hujjat tahlili")
async def analyze_start(message: Message, state: FSMContext):
    await state.set_state(Work.analyze)
    await message.answer("Hujjat matnini yuboring. Bot matn statistikasi va ko'chirmasini ko'rsatadi; AI tahlil qilmaydi.")

@router.message(Work.analyze)
async def analyze_make(message: Message, state: FSMContext):
    if not await allowed(message): return
    await state.clear()
    await message.answer(explain_document(message.text or ""))

async def send_result(message, result, filename):
    if len(result) <= 3800:
        await message.answer("<pre>" + result.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;") + "</pre>")
    data = make_docx(result)
    await message.answer_document(BufferedInputFile(data, filename=f"{filename}.docx"))

@router.message(F.text == "📷 Rasmdan matn")
async def image_help(message: Message):
    await message.answer("Rasmni yuboring. OCR ishlashi uchun kompyuteringizda Tesseract OCR o'rnatilgan bo'lishi kerak. O'rnatilmagan bo'lsa, bot xatolik ko'rsatadi.")

@router.message(F.photo)
async def photo_ocr(message: Message):
    if not await allowed(message): return
    await message.answer("🧐 Rasm OCR qilinmoqda...")
    try:
        import pytesseract
        from PIL import Image
        from io import BytesIO
        photo = message.photo[-1]
        f = await message.bot.get_file(photo.file_id)
        data = await message.bot.download_file(f.file_path)
        img = Image.open(BytesIO(data.read()))
        result = pytesseract.image_to_string(img, lang="uzb+rus+eng")
        await message.answer("<b>Rasmdan olingan matn:</b>\\n\\n" + (result[:3800] or "Matn aniqlanmadi."))
    except Exception as e:
        await message.answer("OCR xatosi. Tesseract OCR va uzb/rus/eng til paketlarini o'rnating. Tafsilot: " + str(e)[:250])

@router.message(F.text == "📕 PDF matni")
async def pdf_help(message: Message):
    await message.answer("PDF faylni yuboring. Matn qatlamiga ega PDF fayllardan matn chiqaraman. Skanerlangan PDF uchun OCR kerak.")

@router.message(F.document)
async def document_handler(message: Message):
    doc = message.document
    if not doc.file_name or not doc.file_name.lower().endswith(".pdf"):
        await message.answer("Hozircha PDF fayl yuboring. Rasmni esa alohida yuboring.")
        return
    if not await allowed(message): return
    if doc.file_size and doc.file_size > 15 * 1024 * 1024:
        await message.answer("Fayl hajmi 15 MB dan oshmasligi kerak.")
        return
    await message.answer("📖 PDF tekshirilmoqda...")
    try:
        f = await message.bot.get_file(doc.file_id)
        stream = await message.bot.download_file(f.file_path)
        text = pdf_text(stream.read())
        if not text:
            await message.answer("PDF ichidan matn topilmadi. Bu skanerlangan PDF bo'lishi mumkin; OCR talab qilinadi.")
            return
        await message.answer_document(BufferedInputFile(text.encode("utf-8"), filename="pdf_matni.txt"))
    except Exception as e:
        await message.answer(f"PDFni o'qishda xatolik: {str(e)[:300]}")

@router.message(F.text == "👤 Profil")
async def profile(message: Message):
    premium = await is_premium(message.from_user.id)
    await message.answer(
        f"👤 <b>Profil</b>\\nID: <code>{message.from_user.id}</code>\\n"
        f"Holat: {'⭐ Premium' if premium else 'Bepul tarif'}\\n"
        f"Kunlik bepul limit: {FREE_DAILY_LIMIT} ta so'rov"
    )

@router.message(F.text == "⭐ Premium")
async def premium(message: Message):
    await message.answer(
        "⭐ <b>Premium</b>\\n\\nPremium tarif uchun limit olib tashlanadi. "
        "Hozircha to'lov avtomatik ulanmagan; admin qo'lda Premium bera oladi."
    )

@router.message(F.text == "ℹ️ Yordam")
async def help_message(message: Message):
    await message.answer(
        "📌 Menyu orqali ariza/CV shablonini yarating, PDF matnini ajrating yoki rasm OCR qiling.\\n"
        "Bu versiyada OpenAI, boshqa AI API yoki internet tarjima API ishlatilmaydi. "
        "Natijalarni rasmiy ishlatishdan oldin tekshiring."
    )
