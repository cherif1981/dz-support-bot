"""Optional Telegram long-polling adapter."""
import os
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters
from app.chatbot import answer_message
from app.database import init_db

load_dotenv()
logger = logging.getLogger(__name__)

WELCOME_MESSAGE = (
    "سلام! مرحبا بيك 👋\n"
    "يمكنك السؤال عن السعر، التوصيل، أوقات العمل، عنوان المحل أو التوفر.\n\n"
    "الأوامر المتاحة:\n"
    "/start - بدء المحادثة\n"
    "/help - طريقة الاستخدام\n"
    "/status - حالة البوت"
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return
    await update.message.reply_text(
        WELCOME_MESSAGE,
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return
    await update.message.reply_text(
        "اكتب سؤالك مباشرة، مثلاً:\n"
        "- شحال التوصيل لولاية البليدة؟\n"
        "- Win rakom?\n"
        "- Quel est le prix?\n"
        "- وقتاش تفتحو؟"
    )

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return
    await update.message.reply_text("البوت يعمل ✅")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return
    customer_id = str(update.effective_user.id)
    try:
        result = answer_message(update.message.text, customer_id)
        reply = result["reply"]
    except Exception:
        logger.exception("Failed to answer Telegram message")
        reply = "صار خطأ مؤقت. حاول مرة أخرى أو تواصل مع صاحب المحل."
    await update.message.reply_text(reply)

def create_application(token: str) -> Application:
    init_db()
    application = Application.builder().token(token).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("status", status))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    return application

def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN in your .env file")
    application = create_application(token)
    application.run_polling()

if __name__ == "__main__":
    main()
