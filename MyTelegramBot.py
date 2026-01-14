import logging
import json
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
from datetime import datetime

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Токен вашего бота (ЗАМЕНИТЕ НА РЕАЛЬНЫЙ!)
BOT_TOKEN = "8073039524:AAHZ0zPBLS_uVQxIXjemvuJAJtEPp1Eg0GA"

# Админ пароль
ADMIN_PASSWORD = "12345678AWE"

# Цены подписок
SUBSCRIPTIONS = {
    "1 день": {"price": 5, "access_link": "https://example.com/access/1day"},
    "3 дня": {"price": 13, "access_link": "https://example.com/access/3days"},
    "1 неделя": {"price": 100, "access_link": "https://example.com/access/week"},
    "Месяц": {"price": 549, "access_link": "https://example.com/access/month"},
    "Навсегда": {"price": 1500, "access_link": "https://example.com/access/forever"}
}

# Суммы для пополнения баланса
BALANCE_TOPUP_AMOUNTS = {
    "10 рублей": {"price": 10, "payment_link": "https://example.com/topup/10"},
    "30 рублей": {"price": 30, "payment_link": "https://example.com/topup/30"},
    "50 рублей": {"price": 50, "payment_link": "https://example.com/topup/50"},
    "100 рублей": {"price": 100, "payment_link": "https://example.com/topup/100"},
    "200 рублей": {"price": 200, "payment_link": "https://example.com/topup/200"},
    "500 рублей": {"price": 500, "payment_link": "https://example.com/topup/500"},
    "1000 рублей": {"price": 1000, "payment_link": "https://example.com/topup/1000"}
}

# Файл для хранения балансов
BALANCE_FILE = "balances.json"

# Хранилище данных
pending_payments = []
user_questions = []
confirmed_payments = []
pending_topups = []  # Ожидающие пополнения

# ==================== РАБОТА С БАЛАНСАМИ ====================

def load_balances():
    """Загрузить балансы из файла"""
    if os.path.exists(BALANCE_FILE):
        try:
            with open(BALANCE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Ошибка загрузки балансов: {e}")
            return {}
    return {}

def save_balances(balances):
    """Сохранить балансы в файл"""
    try:
        with open(BALANCE_FILE, 'w', encoding='utf-8') as f:
            json.dump(balances, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Ошибка сохранения балансов: {e}")

def get_user_balance(user_id):
    """Получить баланс пользователя"""
    balances = load_balances()
    return balances.get(str(user_id), 0)

def update_user_balance(user_id, amount):
    """Обновить баланс пользователя"""
    balances = load_balances()
    user_id_str = str(user_id)
    current_balance = balances.get(user_id_str, 0)
    balances[user_id_str] = current_balance + amount
    save_balances(balances)

def format_balance(balance):
    """Форматировать баланс для отображения"""
    return f"{balance}₽"

# ==================== ОСНОВНЫЕ ФУНКЦИИ ====================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user_id = update.message.from_user.id
    
    # Очищаем данные пользователя при каждом новом старте
    if 'is_admin' in context.user_data:
        context.user_data.clear()
    
    # Обычное меню для пользователей
    keyboard = [
        [KeyboardButton("Главное меню🏠"), KeyboardButton("Баланс💰")],
        [KeyboardButton("Тех поддержка👩‍💻"), KeyboardButton("Пополнить баланс💳")],
        [KeyboardButton("Купить подписку💵"), KeyboardButton("Вопросы❔")],
        [KeyboardButton("Админ панель🛡️")]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    await update.message.reply_text(
        "👋 Добро пожаловать! Выберите действие:",
        reply_markup=reply_markup
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик текстовых сообщений"""
    text = update.message.text
    user_id = update.message.from_user.id
    username = update.message.from_user.username or "Без username"
    
    # 1. Проверяем, находится ли пользователь в админ-панели
    if context.user_data.get('is_admin'):
        # Проверяем, находится ли админ в режиме ответа на вопрос
        if context.user_data.get('answering_question_id') is not None:
            await send_answer_to_user(update, context, text)
            return
        await handle_admin_message(update, context)
        return
    
    # 2. Проверяем, ожидаем ли мы пароль для админ-панели
    if context.user_data.get('awaiting_admin_password'):
        if text == ADMIN_PASSWORD:
            context.user_data['is_admin'] = True
            context.user_data['awaiting_admin_password'] = False
            context.user_data['admin_username'] = username
            
            await update.message.reply_text("✅ Авторизация успешна!")
            await show_admin_panel(update, context)
        else:
            await update.message.reply_text("❌ Неверный пароль! Попробуйте снова:")
        return
    
    # 3. Проверяем, ожидаем ли мы вопрос в техподдержку
    if context.user_data.get('awaiting_question'):
        question = text
        user_questions.append({
            'user_id': user_id,
            'username': username,
            'question': question,
            'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'status': 'новый',
            'answer': None,
            'answered_by': None,
            'answer_date': None
        })
        
        context.user_data['awaiting_question'] = False
        
        await update.message.reply_text("✅ Ваш вопрос отправлен в техподдержку! Ожидайте ответа.")
        logger.info(f"Новый вопрос от @{username}: {question}")
        return
    
    # 4. Обработка основных кнопок меню
    if text == "Главное меню🏠":
        await start(update, context)
    
    elif text == "Баланс💰":
        balance = get_user_balance(user_id)
        await update.message.reply_text(f"💰 Ваш баланс: {format_balance(balance)}")
    
    elif text == "Тех поддержка👩‍💻":
        context.user_data['awaiting_question'] = True
        await update.message.reply_text("Напишите сюда свой вопрос❗")
    
    elif text == "Купить подписку💵":
        await show_subscriptions(update, context)
    
    elif text == "Пополнить баланс💳":
        await show_balance_topup(update, context)
    
    elif text == "Вопросы❔":
        await update.message.reply_text("В разработке📢")
    
    elif text == "Админ панель🛡️":
        context.user_data['awaiting_admin_password'] = True
        await update.message.reply_text("🔐 Введите пароль для доступа к админ-панели:")

async def show_balance_topup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать варианты пополнения баланса"""
    keyboard = []
    for amount_name, data in BALANCE_TOPUP_AMOUNTS.items():
        keyboard.append([InlineKeyboardButton(
            f"{amount_name} - {data['price']}₽", 
            callback_data=f"topup_{amount_name}"
        )])
    
    keyboard.append([InlineKeyboardButton("↩️ Назад", callback_data="back_to_menu")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "💰 Насколько хотите пополнить баланс?",
        reply_markup=reply_markup
    )

async def show_subscriptions(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать варианты подписок"""
    user_id = update.message.from_user.id
    balance = get_user_balance(user_id)
    
    keyboard = []
    for sub_name, data in SUBSCRIPTIONS.items():
        can_afford = balance >= data['price']
        emoji = "✅" if can_afford else "❌"
        keyboard.append([InlineKeyboardButton(
            f"{emoji} {sub_name} - {data['price']}₽", 
            callback_data=f"buy_{sub_name}"
        )])
    
    keyboard.append([InlineKeyboardButton("↩️ Назад", callback_data="back_to_menu")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    message_text = "📦 На сколько хотите купить подписку?\n\n"
    for sub_name, data in SUBSCRIPTIONS.items():
        message_text += f"{sub_name} = {data['price']}₽\n"
    
    message_text += f"\n💰 Ваш текущий баланс: {format_balance(balance)}"
    
    await update.message.reply_text(message_text, reply_markup=reply_markup)

# ==================== АДМИН-ПАНЕЛЬ ====================

async def show_admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать админ-панель"""
    if not context.user_data.get('is_admin'):
        await update.message.reply_text("❌ Доступ запрещен!")
        return
    
    # Сбрасываем режим ответа на вопросы при возврате в главное меню админа
    if 'answering_question_id' in context.user_data:
        del context.user_data['answering_question_id']
    
    keyboard = [
        [KeyboardButton("📊 Статистика")],
        [KeyboardButton("💰 Ожидающие платежи")],
        [KeyboardButton("💳 Ожидающие пополнения")],
        [KeyboardButton("❓ Вопросы пользователей")],
        [KeyboardButton("✅ Подтвержденные платежи")],
        [KeyboardButton("🚪 Выйти из админ-панели")]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    await update.message.reply_text(
        f"👑 Админ-панель\n"
        f"Привет, @{context.user_data.get('admin_username', 'Админ')}!\n\n"
        f"Выберите действие:",
        reply_markup=reply_markup
    )

async def handle_admin_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик сообщений в админ-панели"""
    text = update.message.text
    
    if text == "📊 Статистика":
        await show_statistics(update, context)
        return
    
    elif text == "💰 Ожидающие платежи":
        await show_pending_payments(update, context)
        return
    
    elif text == "💳 Ожидающие пополнения":
        await show_pending_topups(update, context)
        return
    
    elif text == "❓ Вопросы пользователей":
        await show_user_questions(update, context)
        return
    
    elif text == "✅ Подтвержденные платежи":
        await show_confirmed_payments(update, context)
        return
    
    elif text == "🚪 Выйти из админ-панели":
        # Выход из админ-панели
        context.user_data.clear()
        
        # Сразу показываем меню пользователя
        keyboard = [
            [KeyboardButton("Главное меню🏠"), KeyboardButton("Баланс💰")],
            [KeyboardButton("Тех поддержка👩‍💻"), KeyboardButton("Пополнить баланс💳")],
            [KeyboardButton("Купить подписку💵"), KeyboardButton("Вопросы❔")],
            [KeyboardButton("Админ панель🛡️")]
        ]
        reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        
        await update.message.reply_text(
            "✅ Вы успешно вышли из админ-панели!\n\n"
            "👋 Добро пожаловать! Выберите действие:",
            reply_markup=reply_markup
        )
        return
    
    elif text == "↩️ Отменить ответ":
        # Отмена режима ответа на вопрос
        if 'answering_question_id' in context.user_data:
            del context.user_data['answering_question_id']
            await update.message.reply_text("❌ Ответ отменен.")
            await show_admin_panel(update, context)
            return

async def show_statistics(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать статистику"""
    new_questions = len([q for q in user_questions if q['status'] == 'новый'])
    answered_questions = len([q for q in user_questions if q['status'] == 'отвечен'])
    
    # Подсчитываем общую сумму балансов
    balances = load_balances()
    total_balance = sum(balances.values())
    
    stats_text = (
        f"📊 Статистика бота\n\n"
        f"💰 Балансы пользователей:\n"
        f"• Всего пользователей с балансом: {len(balances)}\n"
        f"• Общая сумма балансов: {format_balance(total_balance)}\n\n"
        f"📦 Платежи:\n"
        f"• Ожидает подтверждения: {len(pending_payments)}\n"
        f"• Подтверждено: {len(confirmed_payments)}\n"
        f"• Ожидает пополнения: {len(pending_topups)}\n\n"
        f"❓ Вопросы:\n"
        f"• Новые: {new_questions}\n"
        f"• Отвеченные: {answered_questions}\n"
        f"• Всего: {len(user_questions)}\n\n"
        f"🔄 Последнее обновление: {datetime.now().strftime('%H:%M:%S')}"
    )
    
    keyboard = [[InlineKeyboardButton("↩️ Назад в меню админа", callback_data="admin_back")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(stats_text, reply_markup=reply_markup)

async def show_pending_payments(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать ожидающие платежи"""
    if not pending_payments:
        await update.message.reply_text("✅ Нет ожидающих платежей!")
        return
    
    for idx, payment in enumerate(pending_payments):
        message_text = (
            f"🆔 ID: {idx}\n"
            f"👤 Пользователь: @{payment['username']}\n"
            f"🆔 User ID: {payment['user_id']}\n"
            f"📦 Подписка: {payment['subscription']}\n"
            f"💰 Стоимость: {payment['price']}₽\n"
            f"🔑 Ссылка доступа: {payment.get('access_link', 'Не указана')}\n"
            f"⏰ Дата: {payment['date']}\n"
            f"📊 Статус: {payment['status']}"
        )
        
        keyboard = [[
            InlineKeyboardButton("✅ Подтвердить", callback_data=f"confirm_pay_{idx}"),
            InlineKeyboardButton("↩️ Назад в админ-панель", callback_data="admin_back")
        ]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(message_text, reply_markup=reply_markup)

async def show_pending_topups(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать ожидающие пополнения баланса"""
    if not pending_topups:
        await update.message.reply_text("✅ Нет ожидающих пополнений баланса!")
        return
    
    for idx, topup in enumerate(pending_topups):
        message_text = (
            f"🆔 ID: {idx}\n"
            f"👤 Пользователь: @{topup['username']}\n"
            f"🆔 User ID: {topup['user_id']}\n"
            f"💰 Сумма пополнения: {topup['amount']}₽\n"
            f"🔗 Ссылка оплаты: {topup['payment_link']}\n"
            f"⏰ Дата: {topup['date']}\n"
            f"📊 Статус: {topup['status']}"
        )
        
        keyboard = [[
            InlineKeyboardButton("✅ Подтвердить", callback_data=f"confirm_topup_{idx}"),
            InlineKeyboardButton("↩️ Назад в админ-панель", callback_data="admin_back")
        ]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(message_text, reply_markup=reply_markup)

async def show_user_questions(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать вопросы пользователей"""
    if not user_questions:
        await update.message.reply_text("✅ Нет вопросов от пользователей!")
        return
    
    # Показываем только новые вопросы
    new_questions = [q for q in user_questions if q['status'] == 'новый']
    
    if not new_questions:
        await update.message.reply_text("✅ Нет новых вопросов!")
        return
    
    for idx, question in enumerate(new_questions):
        message_text = (
            f"🆔 ID: {idx}\n"
            f"👤 Пользователь: @{question['username']}\n"
            f"🆔 User ID: {question['user_id']}\n"
            f"❓ Вопрос: {question['question']}\n"
            f"⏰ Дата: {question['date']}\n"
            f"📊 Статус: {question['status']}"
        )
        
        keyboard = [[
            InlineKeyboardButton("✅ Прочитано", callback_data=f"read_{idx}"),
            InlineKeyboardButton("💬 Ответить", callback_data=f"answer_{idx}"),
            InlineKeyboardButton("↩️ Назад в админ-панель", callback_data="admin_back")
        ]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(message_text, reply_markup=reply_markup)

async def send_answer_to_user(update: Update, context: ContextTypes.DEFAULT_TYPE, answer_text: str):
    """Отправить ответ пользователю"""
    question_id = context.user_data['answering_question_id']
    
    if question_id < len(user_questions):
        question = user_questions[question_id]
        
        try:
            # Отправляем ответ пользователю
            await context.bot.send_message(
                chat_id=question['user_id'],
                text=f"📩 Ответ от поддержки на ваш вопрос:\n\n"
                     f"❓ Ваш вопрос: {question['question']}\n"
                     f"💬 Ответ: {answer_text}\n\n"
                     f"Если у вас остались вопросы, напишите нам снова!"
            )
            
            # Обновляем информацию о вопросе
            user_questions[question_id]['status'] = 'отвечен'
            user_questions[question_id]['answer'] = answer_text
            user_questions[question_id]['answered_by'] = context.user_data.get('admin_username', 'Админ')
            user_questions[question_id]['answer_date'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Уведомляем админа
            await update.message.reply_text(f"✅ Ответ отправлен пользователю @{question['username']}!")
            
        except Exception as e:
            logger.error(f"Ошибка отправки ответа: {e}")
            await update.message.reply_text(f"❌ Ошибка отправки: {e}")
    
    # Очищаем режим ответа
    del context.user_data['answering_question_id']
    await show_admin_panel(update, context)

async def show_confirmed_payments(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать подтвержденные платежи"""
    if not confirmed_payments:
        await update.message.reply_text("✅ Нет подтвержденных платежей!")
        return
    
    # Показываем последние 5 платежей
    recent_payments = confirmed_payments[-5:] if len(confirmed_payments) > 5 else confirmed_payments
    
    message_text = "✅ Последние подтвержденные платежи:\n\n"
    
    for payment in recent_payments:
        message_text += (
            f"👤 @{payment['username']}\n"
            f"📦 {payment['subscription']} ({payment['price']}₽)\n"
            f"⏰ {payment['date']}\n"
            f"──────────────\n"
        )
    
    keyboard = [[InlineKeyboardButton("↩️ Назад в админ-панель", callback_data="admin_back")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(message_text, reply_markup=reply_markup)

# ==================== CALLBACK ОБРАБОТЧИК ====================

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик нажатий на inline-кнопки"""
    query = update.callback_query
    await query.answer()
    
    # Покупка подписки
    if query.data.startswith("buy_"):
        sub_name = query.data[4:]  # Убираем "buy_"
        
        if sub_name in SUBSCRIPTIONS:
            price = SUBSCRIPTIONS[sub_name]["price"]
            access_link = SUBSCRIPTIONS[sub_name]["access_link"]
            user_id = query.from_user.id
            balance = get_user_balance(user_id)
            
            # Проверяем баланс
            if balance >= price:
                # Списываем деньги с баланса
                update_user_balance(user_id, -price)
                
                # Записываем покупку
                confirmed_payments.append({
                    'user_id': user_id,
                    'username': query.from_user.username or "Нет username",
                    'subscription': sub_name,
                    'price': price,
                    'access_link': access_link,
                    'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'status': 'куплено с баланса'
                })
                
                await query.edit_message_text(
                    f"✅ Подписка куплена успешно!\n\n"
                    f"📦 Подписка: {sub_name}\n"
                    f"💰 Списано с баланса: {price}₽\n"
                    f"💰 Остаток на балансе: {format_balance(get_user_balance(user_id))}\n"
                    f"🔑 Вот ваша ссылка: {access_link}\n\n"
                    f"Приятного использования! ✨"
                )
                
                logger.info(f"Покупка подписки с баланса: {user_id} - {sub_name}")
            else:
                await query.edit_message_text(
                    f"❌ Не достаточно средств на балансе!\n\n"
                    f"📦 Подписка: {sub_name}\n"
                    f"💰 Нужно: {price}₽\n"
                    f"💰 На балансе: {format_balance(balance)}\n\n"
                    f"Пополните баланс и попробуйте снова."
                )
    
    # Пополнение баланса
    elif query.data.startswith("topup_"):
        amount_name = query.data[6:]  # Убираем "topup_"
        
        if amount_name in BALANCE_TOPUP_AMOUNTS:
            amount_data = BALANCE_TOPUP_AMOUNTS[amount_name]
            amount = amount_data["price"]
            payment_link = amount_data["payment_link"]
            
            # Добавляем в ожидающие пополнения
            pending_topups.append({
                'user_id': query.from_user.id,
                'username': query.from_user.username or "Нет username",
                'amount': amount,
                'payment_link': payment_link,
                'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'status': 'ожидает'
            })
            
            await query.edit_message_text(
                f"💳 Запрос на пополнение баланса\n\n"
                f"💰 Сумма: {amount}₽\n"
                f"🔗 Вот ваша ссылка для пополнения:\n{payment_link}\n\n"
                f"⏳ Ожидайте подтверждения администратора!"
            )
            
            logger.info(f"Запрос на пополнение баланса: {query.from_user.id} - {amount}₽")
    
    # Админские функции
    elif query.data.startswith("confirm_pay_"):
        # Подтверждение платежа (старая система)
        payment_id = int(query.data.split("_")[2])
        if payment_id < len(pending_payments):
            payment = pending_payments[payment_id]
            payment['status'] = 'подтвержден'
            payment['confirmed_date'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            payment['confirmed_by'] = query.from_user.username or "Админ"
            
            # Отправляем сообщение пользователю с ссылкой
            try:
                await context.bot.send_message(
                    chat_id=payment['user_id'],
                    text=f"✅ Покупка подтверждена!\n\n"
                         f"📦 Подписка: {payment['subscription']}\n"
                         f"🔑 Вот ваша ссылка: {payment['access_link']}\n\n"
                         f"Приятного использования! ✨"
                )
                logger.info(f"Ссылка отправлена пользователю {payment['user_id']}")
            except Exception as e:
                logger.error(f"Ошибка отправки ссылки: {e}")
                await query.edit_message_text(
                    f"✅ Платеж подтвержден, но не удалось отправить ссылку пользователю!\n"
                    f"Ошибка: {e}"
                )
                return
            
            # Добавляем в подтвержденные и удаляем из ожидающих
            confirmed_payments.append(payment)
            pending_payments.pop(payment_id)
            
            await query.edit_message_text(
                f"✅ Платеж подтвержден и ссылка отправлена!\n"
                f"Пользователь: @{payment['username']}\n"
                f"Подписка: {payment['subscription']}\n"
                f"Ссылка: {payment['access_link']}"
            )
    
    elif query.data.startswith("confirm_topup_"):
        # Подтверждение пополнения баланса
        topup_id = int(query.data.split("_")[2])
        if topup_id < len(pending_topups):
            topup = pending_topups[topup_id]
            topup['status'] = 'подтвержден'
            topup['confirmed_date'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            topup['confirmed_by'] = query.from_user.username or "Админ"
            
            # Пополняем баланс пользователя
            update_user_balance(topup['user_id'], topup['amount'])
            
            # Отправляем сообщение пользователю
            try:
                await context.bot.send_message(
                    chat_id=topup['user_id'],
                    text=f"✅ Баланс пополнен успешно!\n\n"
                         f"💰 Пополнено: {topup['amount']}₽\n"
                         f"💰 Теперь на вашем балансе: {format_balance(get_user_balance(topup['user_id']))}\n\n"
                         f"Спасибо за пополнение! 💰"
                )
                logger.info(f"Баланс пополнен: {topup['user_id']} - {topup['amount']}₽")
            except Exception as e:
                logger.error(f"Ошибка отправки уведомления: {e}")
                await query.edit_message_text(
                    f"✅ Пополнение подтверждено, но не удалось уведомить пользователя!\n"
                    f"Ошибка: {e}"
                )
                return
            
            # Удаляем из ожидающих
            pending_topups.pop(topup_id)
            
            await query.edit_message_text(
                f"✅ Пополнение баланса подтверждено!\n"
                f"Пользователь: @{topup['username']}\n"
                f"Сумма: {topup['amount']}₽\n"
                f"Новый баланс: {format_balance(get_user_balance(topup['user_id']))}"
            )
    
    elif query.data.startswith("read_"):
        # Отметить вопрос как прочитанный
        question_id = int(query.data.split("_")[1])
        if question_id < len(user_questions):
            user_questions[question_id]['status'] = 'прочитан'
            await query.edit_message_text(
                f"✅ Вопрос отмечен как прочитанный!\n"
                f"Пользователь: @{user_questions[question_id]['username']}"
            )
    
    elif query.data.startswith("answer_"):
        # Начать ответ на вопрос
        question_id = int(query.data.split("_")[1])
        if question_id < len(user_questions):
            question = user_questions[question_id]
            
            # Входим в режим ответа
            context.user_data['answering_question_id'] = question_id
            
            # Показываем клавиатуру для отмены
            keyboard = [[KeyboardButton("↩️ Отменить ответ")]]
            reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
            
            await query.message.reply_text(
                f"💬 Ответ на вопрос от @{question['username']}:\n"
                f"❓ Вопрос: {question['question']}\n\n"
                f"Введите ваш ответ:",
                reply_markup=reply_markup
            )
    
    elif query.data == "admin_back":
        # Возврат в админ-панель
        await show_admin_panel(update, context)
    
    elif query.data == "back_to_menu":
        # Возврат в главное меню
        await start(update, context)

# ==================== ЗАПУСК БОТА ====================

def main():
    """Запуск бота"""
    print("=" * 60)
    print("🤖 TELEGRAM БОТ - СИСТЕМА БАЛАНСА")
    print("=" * 60)
    print("✅ Новые функции:")
    print("• Система баланса пользователей")
    print("• Пополнение баланса (требует подтверждения админа)")
    print("• Покупка подписок с баланса")
    print("• Кнопка 'Баланс' для просмотра")
    print("• Кнопка 'Пополнить баланс'")
    print("=" * 60)
    
    # Проверка токена
    if BOT_TOKEN == "8424984546:AAFmvw3NKimU4JzNwTCW0DyHnUs6ef_mic":
        print("⚠️  ВНИМАНИЕ: Используется тестовый токен!")
        print("⚠️  Замените BOT_TOKEN на реальный токен от @BotFather")
        print("=" * 60)
    
    try:
        # Создаем приложение
        application = Application.builder().token(BOT_TOKEN).build()
        
        # Добавляем обработчики
        application.add_handler(CommandHandler("start", start))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        application.add_handler(CallbackQueryHandler(button_callback))
        
        print("✅ Бот запускается...")
        print(f"🔑 Пароль админ-панели: {ADMIN_PASSWORD}")
        print(f"💰 Файл балансов: {BALANCE_FILE}")
        print("📱 Откройте Telegram и напишите /start вашему боту")
        print("=" * 60)
        print("🔄 Бот работает. Для остановки нажмите Ctrl+C")
        print("=" * 60)
        
        # Автозапуск
        application.run_polling(allowed_updates=Update.ALL_TYPES)
        
    except KeyboardInterrupt:
        print("\n\n🛑 Бот остановлен пользователем (Ctrl+C)")
        print("👋 До свидания!")
    except Exception as e:
        print(f"\n❌ Ошибка при запуске: {type(e).__name__}: {e}")
        print("\n🔧 Возможные причины:")
        print("1. Неправильный токен бота")
        print("2. Проблемы с интернет-соединением")
        print("3. Бот заблокирован или не создан")
        print("\n📝 Как исправить:")
        print("1. Создайте бота через @BotFather")
        print("2. Получите новый токен")
        print("3. Замените BOT_TOKEN в коде")
        print("=" * 60)

if __name__ == '__main__':
    main()