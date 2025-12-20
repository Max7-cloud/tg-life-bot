import asyncio
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters

TOKEN = 8432572520:AAHl-ku5udSYmQ4mvGt5aAnd1uYoW0GWvkQ

user_data = {}  # Хранение данных по пользователю (возраст, привычки, режим)

# ===== Функция генерации квадратиков =====
def get_life_squares(age, bad_habits=[]):
    total_months = 100*12
    lived = age*12
    lost = sum([12 for _ in bad_habits])  # 1 год = 12 месяцев за привычку
    lived -= lost
    lived = max(0, lived)
    squares = "⬛"*lived + "⬜"*(total_months-lived)
    return squares

# ===== /start =====
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_data[chat_id] = {"age": None, "bad_habits": [], "mode": None}

    keyboard = [[InlineKeyboardButton("🟢 Стать лучше", callback_data='improve')]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "🕯 Приветствую тебя, одинокий путник.\n\n"
        "Ты здесь не случайно.\nКаждый день — это шаг.\nКаково твоё желание?", 
        reply_markup=reply_markup
    )

# ===== Обработка кнопок =====
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    chat_id = query.message.chat.id
    await query.answer()

    data = query.data
    if data == 'improve':
        keyboard = [[InlineKeyboardButton("Продолжить", callback_data='ask_age')]]
        await query.edit_message_text("Сколько тебе лет?\nНапиши числом.", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == 'ask_age':
        await query.edit_message_text("Теперь расскажи о своих вредных привычках.\nВыбери все подходящие кнопки ниже:")
        keyboard = [
            [InlineKeyboardButton("🚬 Курю", callback_data='habit_smoke')],
            [InlineKeyboardButton("🍺 Алкоголь", callback_data='habit_alcohol')],
            [InlineKeyboardButton("😴 Недосып", callback_data='habit_sleep')],
            [InlineKeyboardButton("❌ Ничего", callback_data='habit_none')],
        ]
        await query.message.reply_text("Нажми кнопки:", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data.startswith('habit_'):
        habit = data.split('_')[1]
        if habit == "none":
            user_data[chat_id]['bad_habits'] = []
        else:
            if habit not in user_data[chat_id]['bad_habits']:
                user_data[chat_id]['bad_habits'].append(habit)
        keyboard = [
            [InlineKeyboardButton("🌱 Лайт", callback_data='mode_light')],
            [InlineKeyboardButton("⚔️ Жёсткий", callback_data='mode_hard')]
        ]
        await query.message.reply_text("Выбери режим:", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == 'mode_light':
        user_data[chat_id]['mode'] = 'light'
        age = user_data[chat_id]['age'] or 25
        squares = get_life_squares(age, user_data[chat_id]['bad_habits'])
        await query.message.reply_text(f"Лайт режим активирован.\n\nВот твои квадратики:\n{squares}\nНе бойся, мы всё вернём!")
    elif data == 'mode_hard':
        user_data[chat_id]['mode'] = 'hard'
        age = user_data[chat_id]['age'] or 25
        squares = get_life_squares(age, user_data[chat_id]['bad_habits'])
        await query.message.reply_text(f"Жёсткий режим активирован.\n\nВот твои квадратики:\n{squares}\nДааа, вот это сбился с курса. Время перестроиться!")

# ===== Получение возраста =====
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    text = update.message.text
    if chat_id in user_data and user_data[chat_id]['age'] is None:
        if text.isdigit() and 0 < int(text) < 120:
            user_data[chat_id]['age'] = int(text)
            await update.message.reply_text(f"Отлично! Твой возраст {text} лет.")
        else:
            await update.message.reply_text("Пожалуйста, введи число от 1 до 120.")

# ===== Напоминания каждые 2 часа, тихие часы 22:00-7:00 =====
async def reminders(context: ContextTypes.DEFAULT_TYPE):
    now = datetime.now()
    if 7 <= now.hour < 22:
        for chat_id, data in user_data.items():
            await context.bot.send_message(chat_id, "🫵 Эй, не забудь проверить свои квадратики!")

# ===== Запуск =====
if __name__ == '__main__':
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))

    # Напоминания каждые 2 часа
    job_queue = app.job_queue
    job_queue.run_repeating(reminders, interval=7200, first=10)  # 7200 секунд = 2 часа

    app.run_polling()
