import os
import pdfplumber
from gtts import gTTS
from telegram import Update
from telegram.ext import Application, MessageHandler, CommandHandler, ContextTypes, filters

TOKEN = "8612764369:AAFWFAzU100LfbHXfFE2GC7eDkim5AgHT0M"
# ---------------- MEMORY ----------------
user_state = {}

# ---------------- PDF TEXT EXTRACTION ----------------
def extract_text(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

    return text

# ---------------- SPLIT TEXT ----------------
def split_text(text, size=800):
    return [text[i:i+size] for i in range(0, len(text), size)]

# ---------------- START ----------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📚 Send me a PDF and I’ll help you read or study it."
    )

# ---------------- HANDLE PDF ----------------
async def handle_pdf(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    file = await update.message.document.get_file()
    pdf_path = f"{user_id}.pdf"
    await file.download_to_drive(pdf_path)

    text = extract_text(pdf_path)

    user_state[user_id] = {
        "text": text
    }

    os.remove(pdf_path)

    await update.message.reply_text(
        "How do you want this PDF?\n\n"
        "1 📖 Raw Read\n"
        "2 🧠 Study Mode\n"
        "3 🎧 Audio Only\n\n"
        "Reply with 1, 2, or 3"
    )

# ---------------- HANDLE CHOICE ----------------
async def handle_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    choice = update.message.text.strip()

    state = user_state.get(user_id)

    if not state:
        return

    text = state["text"]

    # ---------------- RAW MODE ----------------
    if choice == "1":
        await update.message.reply_text("📖 Starting Raw Read...")

        chunks = split_text(text)

        for chunk in chunks:
            tts = gTTS(chunk)
            audio_file = f"{user_id}.mp3"
            tts.save(audio_file)

            await update.message.reply_audio(audio=open(audio_file, "rb"))

            os.remove(audio_file)

    # ---------------- STUDY MODE ----------------
    elif choice == "2":
        await update.message.reply_text("🧠 Study Mode Activated")

        summary = text[:1000]  # simple placeholder (upgrade later with AI)

        await update.message.reply_text("📌 SUMMARY:\n" + summary)

        await update.message.reply_text(
            "💡 Tip: I can also generate quizzes if you upgrade me later."
        )

    # ---------------- AUDIO ONLY ----------------
    elif choice == "3":
        await update.message.reply_text("🎧 Converting to Audio...")

        tts = gTTS(text[:4000])  # prevent overload
        audio_file = f"{user_id}.mp3"
        tts.save(audio_file)

        await update.message.reply_audio(audio=open(audio_file, "rb"))

        os.remove(audio_file)

    else:
        await update.message.reply_text("Please choose 1, 2, or 3.")

# ---------------- BOT SETUP ----------------
app = Application.builder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.Document.PDF, handle_pdf))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_choice))

print("Bot is running...")
app.run_polling()