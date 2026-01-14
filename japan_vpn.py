import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Токен админского бота - замените на реальный
ADMIN_TOKEN = "8373599077:AAHno29pg2evB6ClCYgA2YI_qSbPz8n-pfk"
ADMIN_PASSWORD = "12345678AWE"

# Список авторизованных админов
authorized_admins = set()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Старт админского бота"""
    user_id = update.message.from_user.id
    
    if user_id in authorized_admins:
        await show_admin_menu(update)
    else:
        await update.message.reply_text("🔐 Введите пароль для доступа:")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик сообщений"""
    user_id = update.message.from_user.id
    
    if user_id in authorized_admins:
        # Админ уже авторизован
        text = update.message.text
        
        if text == "🔄 Обновить":
            await show_admin_menu(update)
        else:
            await update.message.reply_text("Используйте кнопки меню")
    else:
        # Проверка пароля
        if update.message.text == ADMIN_PASSWORD:
            authorized_admins.add(user_id)
            await update.message.reply_text("✅ Авторизация успешна!")
            await show_admin_menu(update)
        else:
            await update.message.reply_text("❌ Неверный пароль!")

async def show_admin_menu(update: Update):
    """Показать меню админа"""
    from telegram import ReplyKeyboardMarkup, KeyboardButton
    
    keyboard = [
        [KeyboardButton("🔄 Обновить")],
        [KeyboardButton("📊 Статистика")]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    await update.message.reply_text(
        "👑 Админ-панель\n\n"
        "Здесь будут отображаться:\n"
        "• Вопросы от пользователей\n"
        "• Запросы на покупку подписок\n"
        "• Статистика\n\n"
        "Пока что всё работает через консоль.",
        reply_markup=reply_markup
    )

async def simulate_payment_notification(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Имитация уведомления о платеже (для теста)"""
    if update.message.from_user.id in authorized_admins:
        keyboard = [[
            InlineKeyboardButton("✅ Подтвердить", callback_data="confirm_123"),
            InlineKeyboardButton("❌ Отклонить", callback_data="reject_123")
        ]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "💰 Тестовое уведомление:\n"
            "Пользователь: @test_user\n"
            "Подписка: 1 месяц\n"
            "Сумма: 549₽\n\n"
            "Подтвердить оплату?",
            reply_markup=reply_markup
        )

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик callback-кнопок"""
    query = update.callback_query
    await query.answer()
    
    if query.data == "confirm_123":
        await query.edit_message_text("✅ Платеж подтвержден!")
    elif query.data == "reject_123":
        await query.edit_message_text("❌ Платеж отклонен!")

def main():
    """Запуск админского бота"""
    print("=" * 50)
    print("🛡️ ЗАПУСК АДМИНСКОГО БОТА")
    print("=" * 50)
    
    if ADMIN_TOKEN == "ТОКЕН_ВАШЕГО_АДМИНСКОГО_БОТА":
        print("❌ ОШИБКА: Замените ADMIN_TOKEN на реальный токен!")
        return
    
    try:
        # Создаем приложение
        app = Application.builder().token(ADMIN_TOKEN).build()
        
        # Регистрируем обработчики
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("test", simulate_payment_notification))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        app.add_handler(CallbackQueryHandler(handle_callback))
        
        print("✅ Админский бот запущен!")
        print("🔑 Пароль: 12345678AWE")
        print("📱 Напишите /start в админском боте")
        print("=" * 50)
        
        # Запускаем polling
        app.run_polling()
        
    except Exception as e:
        print(f"❌ Ошибка при запуске: {e}")

if __name__ == '__main__':
    main()