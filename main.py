import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import random
import threading
import time
import signal
import sys

TOKEN = '8792682877:AAHKRz4CJ05KfmdrKfVBcEIS9a2vKzr2swo'
bot = telebot.TeleBot(TOKEN)

CHANNELS = [
    '@+LReJflzWOR00MDU6',
    '@+brkwd5YZY8tiNWVi',
    '@+wm0r3qnxLcA4M2U6',
    '@+nvM6U9acy7g4ZDUy',
    '@+hbceh-QB_HE1MjAy'
]

CHANNEL_LINKS = [
    'https://t.me/+LReJflzWOR00MDU6',
    'https://t.me/+brkwd5YZY8tiNWVi',
    'https://t.me/+wm0r3qnxLcA4M2U6',
    'https://t.me/+nvM6U9acy7g4ZDUy',
    'https://t.me/+hbceh-QB_HE1MjAy'
]

CHANNEL_NAMES = [
    'КАНАЛ #1', 'КАНАЛ #2', 'КАНАЛ #3', 'КАНАЛ #4', 'КАНАЛ #5'
]

pending_users = {}
failed_once = {}
user_mod_version = {}  # Храним выбранную версию мода
running = True


def signal_handler(sig, frame):
    global running
    print("\n🛑 Остановка...")
    running = False
    bot.stop_polling()
    sys.exit(0)


def get_user_first_name(user):
    if user.first_name:
        return user.first_name
    if user.username:
        return user.username
    return "Друг"


def is_subscribed(user_id):
    for i, channel in enumerate(CHANNELS):
        try:
            time.sleep(0.3)
            member = bot.get_chat_member(channel, user_id)
            if member.status not in ['member', 'administrator', 'creator']:
                print(f"❌ Не подписан на {CHANNEL_NAMES[i]}")
                return False
        except Exception as e:
            print(f"⚠️ Ошибка проверки {CHANNEL_NAMES[i]}: {e}")
            return None
    print(f"✅ Пользователь {user_id} подписан на все 5 каналов")
    return True


def send_delayed_mod(chat_id, user_id):
    if not running:
        return
    delay = 56 * 3600
    print(f"⏳ Мод для {user_id} через {delay} секунд...")
    time.sleep(delay)
    if not running or user_id not in pending_users:
        return

    mod_version = user_mod_version.get(user_id, "BASIC")
    del pending_users[user_id]
    del user_mod_version[user_id]

    text = (
        f"🔥 **МОД ГОТОВ!**\n\n"
        f"📱 **{mod_version} версия успешно сгенерирована!**\n\n"
        f"🚀 **Что умеет Telegram Spy Mod:**\n"
        f"👁️ Чтение сообщений собеседника ДО прочтения\n"
        f"📍 Отслеживание геолокации в реальном времени\n"
        f"🎥 Секретный просмотр фото/видео\n"
        f"💬 Перехват удаленных сообщений\n"
        f"🔒 100% скрытый режим работы\n\n"
        f"📥 **Скачай файл ниже — установка 10 секунд!**\n"
        f"⚠️ **Только Android**\n\n"
        f"💎 **Гарантированно работает!**"
    )

    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("📱 Поделиться модом", callback_data="share"))
    try:
        bot.send_message(chat_id, text, reply_markup=markup, parse_mode='Markdown')
    except Exception as e:
        print(f"⚠️ Ошибка отправки мода: {e}")


@bot.message_handler(commands=['start'])
def start(message):
    if not running:
        return

    user_id = message.from_user.id
    failed_once.pop(user_id, None)
    pending_users.pop(user_id, None)
    user_mod_version.pop(user_id, None)

    first_name = get_user_first_name(message.from_user)

    markup = InlineKeyboardMarkup(row_width=1)
    markup.add(InlineKeyboardButton("🔍 БАЗОВЫЙ", callback_data="mod_basic"))
    markup.add(InlineKeyboardButton("🚀 ПРО", callback_data="mod_pro"))
    markup.add(InlineKeyboardButton("💎 PREMIUM", callback_data="mod_premium"))
    markup.add(InlineKeyboardButton("⚡ ULTRA", callback_data="mod_ultra"))

    text = (
        f"👋 {first_name}, привет!\n\n"
        "🔥 Это бот для получения Telegram Spy Mod!\n\n"
        "📱 ШПИОНЬСКИЙ МОД — читай сообщения и смотри гео собеседников!\n\n"
        "🎁 Выбери версию мода ниже 👇"
    )
    bot.send_message(message.chat.id, text, reply_markup=markup, parse_mode='Markdown')


@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    if not running:
        return

    user_id = call.from_user.id
    chat_id = call.message.chat.id
    first_name = get_user_first_name(call.from_user)

    bot.answer_callback_query(call.id)

    # Выбор версии мода
    if call.data.startswith("mod_"):
        mod_version = call.data.split("_")[1].upper()
        user_mod_version[user_id] = mod_version

        markup = InlineKeyboardMarkup()
        for name, link in zip(CHANNEL_NAMES, CHANNEL_LINKS):
            markup.row(InlineKeyboardButton(name, url=link))
        markup.add(InlineKeyboardButton("✅ ГОТОВО", callback_data="check_ready"))

        text = (
            f"🔥 Отлично! Ты выбрал {mod_version} версию!\n\n"
            "Поддержи наших партнёров — благодаря им ты получишь мод!\n\n"
            "📢 Вот ссылки на каналы (кнопки ниже ведут туда же):\n\n"
            f"🔗 КАНАЛ #1: {CHANNEL_LINKS[0]}\n"
            f"🔗 КАНАЛ #2: {CHANNEL_LINKS[1]}\n"
            f"🔗 КАНАЛ #3: {CHANNEL_LINKS[2]}\n"
            f"🔗 КАНАЛ #4: {CHANNEL_LINKS[3]}\n"
            f"🔗 КАНАЛ #5: {CHANNEL_LINKS[4]}\n\n"
            "⚠️ Если Телеграм выдал ошибку при переходе, подожди 3–5 секунд и попробуй снова.\n\n"
            f"✅ После этого нажми «ГОТОВО» чтобы получить {mod_version} мод! 👇"
        )

        bot.edit_message_text(
            text,
            chat_id,
            call.message.message_id,
            reply_markup=markup,
            disable_web_page_preview=True
        )

    elif call.data == "check_ready":
        if failed_once.get(user_id):
            mod_version = user_mod_version.get(user_id, "BASIC")
            text = (
                f"🔥 Отлично! Видим твою подписку на каналы.\n\n"
                f"⏳ Ожидай **56 часов** — за это время мы сгенерируем "
                f"{mod_version} Telegram Spy Mod!\n\n"
                "Такое время ожидания, потому что сейчас много запросов."
            )
            bot.edit_message_text(
                text,
                chat_id,
                call.message.message_id,
                parse_mode='Markdown'
            )

            pending_users[user_id] = chat_id
            t = threading.Thread(target=send_delayed_mod, args=(chat_id, user_id))
            t.daemon = True
            t.start()
            return

        result = is_subscribed(user_id)

        if result is None or result is False:
            failed_once[user_id] = True

            markup = InlineKeyboardMarkup()
            markup.add(InlineKeyboardButton("📢 ПОДПИСАТЬСЯ", callback_data="get_mod_channels"))

            text = (
                f"{first_name}, упс... кажется мы не видим подписку на какой то из каналов"
            )

            bot.edit_message_text(
                text,
                chat_id,
                call.message.message_id,
                reply_markup=markup,
                parse_mode='Markdown'
            )
            return

        if result is True:
            mod_version = user_mod_version.get(user_id, "BASIC")
            text = (
                f"🔥 Отлично! Видим твою подписку на каналы.\n\n"
                f"⏳ Ожидай **56 часов** — за это время мы сгенерируем "
                f"{mod_version} Telegram Spy Mod!\n\n"
                "Такое время ожидания, потому что сейчас много запросов."
            )
            bot.edit_message_text(
                text,
                chat_id,
                call.message.message_id,
                parse_mode='Markdown'
            )

            pending_users[user_id] = chat_id
            t = threading.Thread(target=send_delayed_mod, args=(chat_id, user_id))
            t.daemon = True
            t.start()

    elif call.data == "get_mod_channels":
        mod_version = user_mod_version.get(user_id, "BASIC")
        markup = InlineKeyboardMarkup()
        for name, link in zip(CHANNEL_NAMES, CHANNEL_LINKS):
            markup.row(InlineKeyboardButton(name, url=link))
        markup.add(InlineKeyboardButton("✅ ГОТОВО", callback_data="check_ready"))

        text = (
            f"🔥 Получи свой {mod_version} Spy Mod!\n\n"
            "Поддержи наших партнёров — благодаря им ты получишь мод!\n\n"
            "📢 Вот ссылки на каналы (кнопки ниже ведут туда же):\n\n"
            f"🔗 КАНАЛ #1: {CHANNEL_LINKS[0]}\n"
            f"🔗 КАНАЛ #2: {CHANNEL_LINKS[1]}\n"
            f"🔗 КАНАЛ #3: {CHANNEL_LINKS[2]}\n"
            f"🔗 КАНАЛ #4: {CHANNEL_LINKS[3]}\n"
            f"🔗 КАНАЛ #5: {CHANNEL_LINKS[4]}\n\n"
            f"✅ После подписки нажми «ГОТОВО» чтобы получить {mod_version} мод!"
        )

        bot.edit_message_text(
            text,
            chat_id,
            call.message.message_id,
            reply_markup=markup,
            disable_web_page_preview=True
        )

    elif call.data == "share":
        mod_version = user_mod_version.get(user_id, "BASIC")
        share_text = (
            f"🔥 Получил {mod_version} Telegram Spy Mod!\n"
            "👁️ Читаю сообщения собеседников + геолокация!\n"
            "📱 Попробуй → @messsagemeterrobot"
        )
        try:
            bot.send_message(chat_id, share_text)
        except Exception as e:
            print(f"⚠️ Ошибка при отправке share-сообщения: {e}")


def main():
    global running
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    print("🚀 Telegram Spy Mod Bot запущен!")
    print("📱 Тест: @messsagemeterrobot → /start")
    print(f"📢 Каналов: {len(CHANNELS)}")
    print("🛑 Ctrl+C для остановки")

    try:
        bot.infinity_polling(none_stop=True, interval=1, timeout=30)
    except KeyboardInterrupt:
        running = False
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    finally:
        running = False
        print("🔄 Бот остановлен")


if __name__ == '__main__':
    main()
