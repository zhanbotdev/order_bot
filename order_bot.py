# order_bot.py
import telebot
import logging
import os
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

TOKEN = os.getenv("BOT_TOKEN")
#TOKEN = "8317185214:AAGzQuO0-M96bdjv_L3EHuPfIA1c9sLIvdo"
ADMIN_ID = 1391682657

logging.basicConfig(level=logging.INFO)
bot = telebot.TeleBot(TOKEN, parse_mode="HTML")

user_data = {}


# --- отправляем приветствие с кнопкой ---
@bot.message_handler(commands=['start'])
def send_welcome(message):
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🚀 Начать заявку", callback_data="start_request"))
    bot.send_message(
        message.chat.id,
        "Привет! Нажмите кнопку, чтобы оставить заявку 👇",
        reply_markup=kb
    )


# --- обработка нажатия на кнопку ---
@bot.callback_query_handler(func=lambda call: call.data == "start_request")
def start_request(call: CallbackQuery):
    chat_id = call.message.chat.id
    bot.answer_callback_query(call.id)  # убираем «часики» на кнопке
    bot.send_message(chat_id, "Как вас зовут?")
    user_data[chat_id] = {"step": "name"}


# --- шаг 1: имя ---
@bot.message_handler(func=lambda m: m.chat.id in user_data and user_data[m.chat.id].get("step") == "name")
def handle_name(message):
    chat_id = message.chat.id
    user_data[chat_id]["name"] = message.text.strip()
    user_data[chat_id]["step"] = "phone"
    bot.send_message(chat_id, "Спасибо! Теперь напишите свой телефон (пример: +7700xxxxxxx):")


# --- шаг 2: телефон ---
@bot.message_handler(func=lambda m: m.chat.id in user_data and user_data[m.chat.id].get("step") == "phone")
def handle_phone(message):
    chat_id = message.chat.id
    user_data[chat_id]["phone"] = message.text.strip()
    user_data[chat_id]["step"] = "request"
    bot.send_message(chat_id, "Опишите кратко свою заявку (что нужно, желаемое время связи и т.д.):")


# --- шаг 3: заявка ---
@bot.message_handler(func=lambda m: m.chat.id in user_data and user_data[m.chat.id].get("step") == "request")
def handle_request(message):
    chat_id = message.chat.id
    user_data[chat_id]["request"] = message.text.strip()

    name = user_data[chat_id].get("name", "-")
    phone = user_data[chat_id].get("phone", "-")
    req = user_data[chat_id].get("request", "-")

    # ссылка на пользователя
    user = message.from_user
    if user.username:
        chat_link = f"https://t.me/{user.username}"
    else:
        chat_link = f"tg://user?id={user.id}"

    text_for_admin = (
        "📩 <b>Новая заявка</b>\n"
        f"Имя: {name}\n"
        f"Телефон: {phone}\n"
        f"Сообщение: {req}"
    )

    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("Открыть чат", url=chat_link))

    try:
        bot.send_message(ADMIN_ID, text_for_admin, reply_markup=markup)
        bot.send_message(chat_id, "✅ Ваша заявка отправлена. Спасибо! Мы свяжемся с вами.")
    except Exception as e:
        bot.send_message(chat_id, "❌ Не удалось отправить заявку админу.")
        logging.exception("Ошибка при отправке админу: %s", e)

    user_data.pop(chat_id, None)


# --- обработка всего остального ---
@bot.message_handler(func=lambda m: True)
def default_handler(message):
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🚀 Начать заявку", callback_data="start_request"))
    bot.send_message(message.chat.id, "Нажмите кнопку, чтобы оставить заявку:", reply_markup=kb)


if __name__ == "__main__":
    print("Бот-заявка запущен. Ждём сообщений...")
    bot.infinity_polling()
