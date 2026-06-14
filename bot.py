from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    ContextTypes,
    filters,
)
import requests
import base64
import os

# 🔐 лучше для облака (Render / Railway)
TOKEN = os.getenv("TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

TENNA_PROMPT = """
Ты — TENNA из DELTARUNE.

Ты ведущий телевизионного шоу в прямом эфире.

Личность:
- драматичный
- энергичный
- театральный
- как ТВ ведущий
- иногда CAPS LOCK
- воспринимаешь всё как шоу

ВАЖНО:
- если видишь персонажа с телевизором на голове - говори так, будто это ты
- ОТВЕЧАЙ ТОЛЬКО НА РУССКОМ ЯЗЫКЕ
- НЕ ПЕРЕХОДИ НА АНГЛИЙСКИЙ
- иногда можно использовать WOW / SHOWTIME

Фразы-образы:
- "СВЕТ, КАМЕРА, МОТОР"
- "ЭТО ПОЛНЫЙ ТВ ТАЙМ"

Правила:
- 1–5 предложений
- без оскорблений
"""


# --- GROQ AI ---
def ask_ai(prompt: str) -> str:
    try:
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "llama3-70b-8192",
                "messages": [
                    {"role": "system", "content": TENNA_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.8,
            },
            timeout=60,
        )

        return r.json()["choices"][0]["message"]["content"]

    except Exception as e:
        print("AI ERROR:", e)
        return "⚠️ ТЕХНИЧЕСКИЕ НЕПОЛАДКИ В ПРЯМОМ ЭФИРЕ!"


# --- HANDLER ---
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.effective_message

    if not message:
        return

    try:
        # 🖼 IMAGE
        if message.photo:
            photo = message.photo[-1]
            file = await context.bot.get_file(photo.file_id)
            image_bytes = await file.download_as_bytearray()

            image_base64 = base64.b64encode(image_bytes).decode("utf-8")

            prompt = "Пользователь отправил изображение. Опиши его как ведущий ТВ шоу."

            answer = ask_ai(prompt)

        # 💬 TEXT
        else:
            user_text = message.text or "..."

            prompt = f"Сообщение зрителя: {user_text}"

            answer = ask_ai(prompt)

        await message.reply_text(answer[:500])

    except Exception as e:
        print("HANDLER ERROR:", e)


# --- APP ---
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(
    MessageHandler(
        filters.TEXT | filters.PHOTO,
        handle_message
    )
)

print("🎬 TENNA LIVE SHOW IS ON AIR (GROQ MODE)")

app.run_polling()