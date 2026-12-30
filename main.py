
import os
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes
)

TOKEN = os.getenv("BOT_TOKEN")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أهلاً بك في Kemetrex Tools 🤖\n\n"
        "بوتك الشامل للأدوات الذكية!\n"
        "استخدم /help لمعرفة الأوامر."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🛠️ أدوات Kemetrex Tools\n\n"
        "/start - تشغيل البوت\n"
        "/help - المساعدة\n\n"
        "المزيد من الأدوات قادم قريباً 🚀"
    )


def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN is missing!")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))

    print("Kemetrex Tools Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()

