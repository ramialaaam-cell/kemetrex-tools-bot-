import os
import logging
import asyncpg

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

# ==============================
# LOGGING
# ==============================

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

logger = logging.getLogger(__name__)


# ==============================
# ENVIRONMENT VARIABLES
# ==============================

TOKEN = os.getenv("BOT_TOKEN")
DATABASE_URL = os.getenv("DATABASE_URL")


# ==============================
# DATABASE STARTUP
# ==============================

async def on_startup(application: Application) -> None:

    global DATABASE_URL

    if not DATABASE_URL:
        raise RuntimeError(
            "DATABASE_URL is missing in environment variables!"
        )

    pool = None

    try:
        pool = await asyncpg.create_pool(
            dsn=DATABASE_URL,
            min_size=1,
            max_size=5,
            command_timeout=30,
        )

        async with pool.acquire() as connection:

            await connection.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    telegram_id BIGINT PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    language_code TEXT,
                    created_at TIMESTAMPTZ DEFAULT NOW(),
                    last_seen_at TIMESTAMPTZ DEFAULT NOW()
                );
            """)

            await connection.fetchval("SELECT 1")

        application.bot_data["db_pool"] = pool

        logger.info(
            "PostgreSQL connected successfully!"
        )

        logger.info(
            "Users table is ready!"
        )

    except Exception:
        if pool is not None:
            await pool.close()

        logger.exception(
            "Database initialization failed!"
        )

        raise


# ==============================
# DATABASE SHUTDOWN
# ==============================

async def on_shutdown(application: Application) -> None:

    pool = application.bot_data.pop("db_pool", None)

    if pool is not None:
        await pool.close()

        logger.info(
            "PostgreSQL connection pool closed."
        )


# ==============================
# SAVE TELEGRAM USERS
# ==============================

async def save_user(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:

    user = update.effective_user

    if user is None:
        return

    pool = context.application.bot_data.get("db_pool")

    if pool is None:
        raise RuntimeError(
            "Database connection is not initialized!"
        )

    await pool.execute(
        """
        INSERT INTO users (
            telegram_id,
            username,
            first_name,
            last_name,
            language_code
        )
        VALUES ($1, $2, $3, $4, $5)

        ON CONFLICT (telegram_id)
        DO UPDATE SET
            username = EXCLUDED.username,
            first_name = EXCLUDED.first_name,
            last_name = EXCLUDED.last_name,
            language_code = EXCLUDED.language_code,
            last_seen_at = NOW();
        """,
        user.id,
        user.username,
        user.first_name,
        user.last_name,
        user.language_code,
    )


# ==============================
# START COMMAND
# ==============================

async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:

    await save_user(update, context)

    await update.effective_message.reply_text(
        "🤖 أهلاً بك في Kemetrex Tools!\n\n"
        "بوتك الشامل للأدوات الذكية!\n\n"
        "استخدم /help لمعرفة الأوامر."
    )


# ==============================
# HELP COMMAND
# ==============================

async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:

    await save_user(update, context)

    await update.effective_message.reply_text(
        "🛠️ أدوات Kemetrex Tools\n\n"
        "/start - تشغيل البوت\n"
        "/help - المساعدة\n\n"
        "🚀 المزيد من الأدوات قادم قريباً!"
    )


# ==============================
# MAIN APPLICATION
# ==============================

def main():

    if not TOKEN:
        raise RuntimeError(
            "BOT_TOKEN is missing!"
        )

    if not DATABASE_URL:
        raise RuntimeError(
            "DATABASE_URL is missing!"
        )

    app = (
        Application.builder()
        .token(TOKEN)
        .post_init(on_startup)
        .post_shutdown(on_shutdown)
        .build()
    )

    app.add_handler(
        CommandHandler("start", start)
    )

    app.add_handler(
        CommandHandler("help", help_command)
    )

    logger.info(
        "Kemetrex Tools Bot is starting..."
    )

    app.run_polling()


# ==============================
# ENTRY POINT
# ==============================

if __name__ == "__main__":
    main()
