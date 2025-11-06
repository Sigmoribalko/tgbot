import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# --- ВКЛЮЧАЕМ ЛОГИРОВАНИЕ ДЛЯ ОТЛАДКИ ---
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# --- ТВОЙ ТОКЕН ОТ BOTFATHER ---
BOT_TOKEN = "8459053704:AAEDvpIK5MrDvlY3hLadTk7x9jS2ETSBiuU"  # ЗАМЕНИ ЭТО!

# --- БАЗА ДАННЫХ ВОПРОСОВ ДЛЯ КВИЗА ---
QUIZ_DATA = [
    {
        "question": "Какая богиня родилась из головы Зевса в полном боевом облачении?",
        "options": ["Афродита", "Афина", "Артемида", "Гера"],
        "correct_answer": 1
    },
    {
        "question": "Кто украл огонь у богов и подарил его людям?",
        "options": ["Прометей", "Эпиметей", "Атлас", "Икар"],
        "correct_answer": 0
    },
    {
        "question": "Как называется корабль, на котором аргонавты отправились за золотым руном?",
        "options": ["Одиссея", "Арго", "Троя", "Итака"],
        "correct_answer": 1
    },
    {
        "question": "Кто из героев убил Медузу Горгону?",
        "options": ["Тесей", "Персей", "Беллерофонт", "Ясон"],
        "correct_answer": 1
    },
    {
        "question": "Какой город был разрушен после 10-летней осады греками?",
        "options": ["Фивы", "Спарта", "Троя", "Коринф"],
        "correct_answer": 2
    },
    {
        "question": "Кто был отцом Ахиллеса?",
        "options": ["Пелей", "Приам", "Агамемнон", "Менелай"],
        "correct_answer": 0
    },
    {
        "question": "Какая богиня была покровительницей охоты и луны?",
        "options": ["Гера", "Деметра", "Артемида", "Гестия"],
        "correct_answer": 2
    },
    {
        "question": "Кто открыл ящик, выпустив в мир все беды?",
        "options": ["Елена", "Кассандра", "Пандора", "Андромеда"],
        "correct_answer": 2
    },
    {
        "question": "Как звали крылатого коня Беллерофонта?",
        "options": ["Пегас", "Буцефал", "Ксанф", "Балий"],
        "correct_answer": 0
    },
    {
        "question": "Кто был царем богов до Зевса?",
        "options": ["Уран", "Кронос", "Океан", "Тартар"],
        "correct_answer": 1
    }
]

# --- ФУНКЦИИ БОТА ---

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Запустить тест � ", callback_data="start_quiz")],
        [InlineKeyboardButton("Инструкция 📋", callback_data="show_rules")],
        [InlineKeyboardButton("Автор 👨‍💻", callback_data="show_author")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "Добро пожаловать! 🌟\n"
        "Это интеллектуальная викторина по древнегреческой мифологии.\n"
        "Проверьте свои знания и узнайте свой уровень!",
        reply_markup=reply_markup
    )

async def show_rules(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "� <b>Как праоходить тест:</b>\n\n"
        "• Вас ждет 10 вопросов по древнегреческой мифологии\n"
        "• К каждому вопросу предлагается 4 варианта ответа\n"
        "• Выберите один правильный ответ из предложенных\n"
        "• После завершения вы получите оценку своих знаний\n\n"
        "<i>Готовы начать? Нажмите кнопку ниже!</i>",
        parse_mode='HTML',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("Начать тестирование 🚀", callback_data="start_quiz")],
            [InlineKeyboardButton("Назад в меню 🏠", callback_data="back_to_menu")]
        ])
    )

async def show_author(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "👨‍💻 <b>Информация об авторе</b>\n\n"
        "Автор: <b>Роман Никулин</b>\n"
        "Класс: <b>10и5</b>\n\n",
        parse_mode='HTML',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("Назад в меню 🏠", callback_data="back_to_menu")]
        ])
    )

async def back_to_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    keyboard = [
        [InlineKeyboardButton("Запустить тест 🎯", callback_data="start_quiz")],
        [InlineKeyboardButton("Инструкция 📋", callback_data="show_rules")],
        [InlineKeyboardButton("Автор 👨‍💻", callback_data="show_author")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        "Добро пожаловать! 🌟\n"
        "Это интеллектуальная викторина по древнегреческой мифологии.\n"
        "Проверьте свои знания и узнайте свой уровень!",
        reply_markup=reply_markup
    )

async def start_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    context.user_data['correct_answers'] = 0
    context.user_data['current_question'] = 0
    
    await ask_question(update, context)

async def ask_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_data = context.user_data
    current_index = user_data['current_question']
    
    if current_index >= len(QUIZ_DATA):
        await show_results(update, context)
        return
    
    question_data = QUIZ_DATA[current_index]
    
    keyboard = []
    for i, option in enumerate(question_data["options"]):
        keyboard.append([InlineKeyboardButton(option, callback_data=f"answer_{i}")])
    
    await update.callback_query.edit_message_text(
        f"<b>Вопрос {current_index + 1} из {len(QUIZ_DATA)}</b>\n\n"
        f"❓ {question_data['question']}",
        parse_mode='HTML',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def handle_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user_data = context.user_data
    current_index = user_data['current_question']
    question_data = QUIZ_DATA[current_index]
    
    chosen_answer = int(query.data.split('_')[1])
    correct_answer = question_data['correct_answer']
    
    is_correct = chosen_answer == correct_answer
    if is_correct:
        user_data['correct_answers'] += 1
    
    correct_option = question_data['options'][correct_answer]
    
    keyboard = [[InlineKeyboardButton("Продолжить ➡️", callback_data="next_question")]]
    
    await query.edit_message_text(
        f"<b>{'✅ Правильно!' if is_correct else '❌ Неправильно!'}</b>\n\n"
        f"Верный ответ: <b>{correct_option}</b>",
        parse_mode='HTML',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def next_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    context.user_data['current_question'] += 1
    await ask_question(update, context)

async def show_results(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_data = context.user_data
    correct = user_data.get('correct_answers', 0)
    total = len(QUIZ_DATA)
    
    if correct <= 3:
        rank = "Начальный уровень 📚\nРекомендуем изучить материал подробнее и попробовать снова!"
    elif correct <= 6:
        rank = "Средний уровень 📖\nХорошие базовые знания! Есть куда стремиться."
    elif correct <= 9:
        rank = "Высокий уровень 🎓\nОтличные знания! Вы хорошо разбираетесь в теме."
    else:
        rank = "Экспертный уровень 🏆\nПревосходный результат! Вы настоящий знаток мифологии!"
    
    await update.callback_query.edit_message_text(
        f"�️ <b>ТЕСТИРОВАНИЕ ЗАВЕРШЕНО!</b>\n\n"
        f"Ваш результат: <b>{correct} из {total}</b>\n\n"
        f"{rank}\n\n"
        f"Желаете пройти тест повторно?",
        parse_mode='HTML',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("Пройти заново 🔄", callback_data="start_quiz")],
            [InlineKeyboardButton("Главное меню 🏠", callback_data="back_to_menu")]
        ])
    )

# --- ОСНОВНАЯ ФУНКЦИЯ ---
def main():
    application = Application.builder().token(BOT_TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("rules", show_rules))
    
    application.add_handler(CallbackQueryHandler(show_rules, pattern="^show_rules$"))
    application.add_handler(CallbackQueryHandler(show_author, pattern="^show_author$"))
    application.add_handler(CallbackQueryHandler(back_to_menu, pattern="^back_to_menu$"))
    application.add_handler(CallbackQueryHandler(start_quiz, pattern="^start_quiz$"))
    application.add_handler(CallbackQueryHandler(handle_answer, pattern="^answer_"))
    application.add_handler(CallbackQueryHandler(next_question, pattern="^next_question$"))
    
    print("🤖 Викторина-бот успешно запущен и готов к работе!")
    application.run_polling()

if __name__ == '__main__':
    main()