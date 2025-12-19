Python 3.13.7 (v3.13.7:bcee1c32211, Aug 14 2025, 19:10:51) [Clang 16.0.0 (clang-1600.0.26.6)] on darwin
Enter "help" below or click "Help" above for more information.
>>> import asyncio
... from telegram import (
...     Update,
...     InlineKeyboardButton,
...     InlineKeyboardMarkup
... )
... from telegram.ext import (
...     ApplicationBuilder,
...     CommandHandler,
...     CallbackQueryHandler,
...     MessageHandler,
...     ContextTypes,
...     filters
... )
... 
... TOKEN = 8432572520:AAHl-ku5udSYmQ4mvGt5aAnd1uYoW0GWvkQ
... 
... # ---------- Хранилища ----------
... users = {}
... tasks = {}
... 
... # ---------- Утилиты ----------
... 
... def life_grid(age, adjustment):
...     total = 1200 + adjustment
...     lived = min(age * 12, total)
... 
...     grid = ""
...     for i in range(total):
...         grid += "🟥" if i < lived else "⬜"
...         if (i + 1) % 20 == 0:
...             grid += "\n"
...     return grid
... 
... # ---------- Старт ----------
... 
... async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = [[InlineKeyboardButton("🟢 Стать лучше", callback_data="start_path")]]
    await update.message.reply_text(
        "🕯 Приветствую тебя, одинокий путник.\n\n"
        "Ты здесь не случайно.\n"
        "Что-то внутри требует изменений.",
        reply_markup=InlineKeyboardMarkup(kb)
    )

# ---------- Онбординг ----------

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user = query.from_user.id
    await query.answer()

    if query.data == "start_path":
        users[user] = {"step": "age", "adjustment": 0}
        await query.message.reply_text(
            "Сколько тебе лет?\n"
            "Напиши числом."
        )

    elif query.data == "mode_light":
        users[user]["mode"] = "light"
        await query.message.reply_text(
            "Я не буду пугать.\n"
            "Я буду помогать.\n\n"
            "Хочешь аккуратно взглянуть на путь?",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("👀 Посмотреть аккуратно", callback_data="life_light")]
            ])
        )

    elif query.data == "mode_hard":
        users[user]["mode"] = "hard"
        grid = life_grid(users[user]["age"], users[user]["adjustment"])
        await query.message.reply_text(
            f"{grid}\n\n"
            "Да...\n"
            "Ты сбился с курса.\n"
            "Но раз ты здесь — путь ещё есть."
        )

    elif query.data == "life_light":
        grid = life_grid(users[user]["age"], users[user]["adjustment"])
        await query.message.reply_text(
            f"{grid}\n\n"
            "Пугает?\n"
            "Я помогу вернуть часть квадратов.\n"
            "Шаг за шагом."
        )

# ---------- Сообщения ----------

async def messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.id
    text = update.message.text

    if user not in users:
        return

    if users[user]["step"] == "age":
        try:
            age = int(text)
            users[user]["age"] = age
            users[user]["step"] = "habits"

            kb = [
                [InlineKeyboardButton("🚬 Курю", callback_data="smoke_on")],
                [InlineKeyboardButton("❌ Ничего", callback_data="smoke_off")]
            ]

            await update.message.reply_text(
                "Что из этого сейчас с тобой?",
                reply_markup=InlineKeyboardMarkup(kb)
            )
        except:
            await update.message.reply_text("Напиши возраст числом")

# ---------- Привычки ----------

async def habits(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user = query.from_user.id
    await query.answer()

    if query.data == "smoke_on":
        users[user]["adjustment"] -= 60

    users[user]["step"] = "mode"

    kb = [
        [InlineKeyboardButton("🟢 Лайт", callback_data="mode_light")],
        [InlineKeyboardButton("🔴 Жёсткий", callback_data="mode_hard")]
    ]

    await query.message.reply_text(
        "Выбери, как идти дальше:",
        reply_markup=InlineKeyboardMarkup(kb)
    )

# ---------- Напоминание ----------

async def reminder(context: ContextTypes.DEFAULT_TYPE):
    for uid in users.keys():
        await context.bot.send_message(uid, "🫵")

# ---------- MAIN ----------

async def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(CallbackQueryHandler(habits, pattern="smoke_"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, messages))

    app.job_queue.run_repeating(reminder, interval=7200, first=60)

    await app.run_polling()

if __name__ == "__main__":
    asyncio.run(main())
