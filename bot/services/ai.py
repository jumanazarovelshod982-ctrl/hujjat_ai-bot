from datetime import date

def make_application(raw: str) -> str:
    lines = [x.strip() for x in raw.splitlines() if x.strip()]
    details = "\n".join(f"   {x}" for x in lines) or "   [Ma'lumotlarni kiriting]"
    return (
        "                         ARIZA\n\n"
        "Kimga: __________________________________\n"
        "Kimdan: _________________________________\n\n"
        "Men quyidagi masala yuzasidan murojaat qilmoqdaman:\n"
        f"{details}\n\n"
        "Yuqoridagi holatni ko'rib chiqishingizni so'rayman.\n\n"
        "Sana: ____ / ____ / ______       Imzo: __________"
    )

def make_cv(raw: str) -> str:
    return (
        "                         TARJIMAYI HOL / CV\n\n"
        "SHAXSIY MA'LUMOTLAR\n"
        f"{raw.strip()}\n\n"
        "MAQSAD\n"
        "[Qaysi lavozim yoki yo'nalishda ishlamoqchi ekaningizni yozing]\n\n"
        "TA'LIM\n"
        "[Ta'lim muassasasi, yo'nalish va bitirgan yil]\n\n"
        "ISH TAJRIBASI\n"
        "[Tashkilot, lavozim va ishlagan davr]\n\n"
        "KO'NIKMALAR\n"
        "[Kasbiy va shaxsiy ko'nikmalar]\n\n"
        "TAVSIYANOMALAR\n"
        "[Zarur bo'lsa, tavsiyanoma beruvchi shaxs]"
    )

def translate_text(raw: str) -> str:
    # Offline phrase-level helper; it does not claim to be a full translator.
    import re
    match = re.match(r"^\s*(o'zbek|uzbek|rus|russian|ingliz|english)\s*(?:tiliga)?\s*:\s*(.*)$", raw, re.I | re.S)
    if not match:
        return ("Avtomatik to'liq tarjima uchun internetdagi tarjima xizmati kerak bo'ladi.\n"
                "Bu bot AI/API ishlatmaydi. Matnni quyidagi ko'rinishda kiriting:\n"
                "Rus tiliga: ...\n\n"
                "Hozircha faqat hujjat shablonlari va matnni ajratish funksiyalari mavjud.")
    target, text = match.group(1).lower(), match.group(2).strip()
    phrases = {
        "salom": {"rus": "Здравствуйте", "ingliz": "Hello", "english": "Hello"},
        "rahmat": {"rus": "Спасибо", "ingliz": "Thank you", "english": "Thank you"},
        "xayr": {"rus": "До свидания", "ingliz": "Goodbye", "english": "Goodbye"},
        "iltimos": {"rus": "Пожалуйста", "ingliz": "Please", "english": "Please"},
    }
    key = text.lower().strip(" .!?")
    dest = "rus" if target in ("rus", "russian") else "ingliz"
    translated = phrases.get(key, {}).get(dest)
    if translated:
        return f"Offline lug'at tarjimasi:\n{translated}\n\nEslatma: bu to'liq tarjimon emas."
    return ("Bu bot AI yoki tashqi tarjima API ishlatmaydi, shuning uchun murakkab matnni "
            "avtomatik tarjima qila olmaydi. Tarjima funksiyasi hozircha kichik offline lug'at bilan cheklangan.")

def explain_document(raw: str) -> str:
    cleaned = raw.strip()
    if not cleaned:
        return "Tahlil uchun matn topilmadi."
    words = len(cleaned.split())
    lines = [line.strip() for line in cleaned.splitlines() if line.strip()]
    return (
        "HUJJAT HAQIDA ODDIY MA'LUMOT\n\n"
        f"Belgilar soni: {len(cleaned)}\n"
        f"So'zlar soni: {words}\n"
        f"Matn qatorlari: {len(lines)}\n\n"
        "Matnning boshlanishi:\n"
        + cleaned[:2500]
        + "\n\nEslatma: bu avtomatik huquqiy yoki mazmuniy xulosa emas; "
          "bot faqat matn statistikasi va ko'chirmasini ko'rsatadi."
    )
