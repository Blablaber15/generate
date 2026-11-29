from config import *
import requests
from telebot import TeleBot

from logic import generate_image, generate_video

bot = TeleBot(API_KEY_TG)

@bot.message_handler(commands=['start'])
def start_command(message):
    welcome_text = (
        f"👋 <b>Привет, {message.from_user.first_name}!</b>\n\n"
        f"🤖 Я твой персональный <b>Бот для генерации изображений</b>.\n"
        f"💡 Просто отправь мне текстовое описание, и я сгенерирую для тебя уникальное изображение!\n\n"
        f"💡 Для генерации сайта используй команду /generate_site,для генерации изображений - /generate_image,для генерации видео - /generate_video\n\n"
    )
    bot.send_message(message.chat.id, welcome_text, parse_mode='HTML')

@bot.message_handler(commands=["generate_image"], func=lambda message: True)
def handle_message(message):
    prompt = message.text.partition(" ")[2].strip()
    if not prompt:
        bot.send_message(message.chat.id, "Пожалуйста, отправьте текстовое описание.")
        return

    bot.send_message(message.chat.id, "⏳ Генерация изображения...")
    try:
        image_data = generate_image(prompt)
        bot.send_photo(message.chat.id, photo=image_data)
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Произошла ошибка при генерации изображения: {e}")


@bot.message_handler(commands=["generate_site"], func=lambda message: True)
def handle_site_generation(message):
    prompt = message.text.partition(" ")[2].strip()
    if not prompt:
        bot.send_message(message.chat.id, "Пожалуйста, отправьте текстовое описание для генерации сайта.Только одностраничные сайты!")
        return

    bot.send_message(message.chat.id, "⏳ Генерация сайта...")
    try:
        response = requests.post(
            "https://inference.dahl.global/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY_INF}",
                "Content-Type": "application/json",
            },
            json={
                "model": "MiniMaxAI/MiniMax-M2.7",
                "messages": [
                    {
                        "role": "system",
                        "content": "Верни готовый одностраничный HTML-код с встроенными CSS и JavaScript.",
                    },
                    {"role": "user", "content": prompt},
                ],
            },
            timeout=120,
        )
        response.raise_for_status()

        result = response.json()
        site_code = result["choices"][0]["message"]["content"]

        for start in range(0, len(site_code), 4096):
            bot.send_message(message.chat.id, site_code[start:start + 4096])
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Произошла ошибка при генерации сайта: {e}")

@bot.message_handler(commands=["generate_video"], func=lambda message: True)
def handle_video_generation(message):
    prompt = message.text.partition(" ")[2].strip()
    if not prompt:
        bot.send_message(message.chat.id, "Пожалуйста, отправьте текстовое описание для генерации видео.")
        return

    bot.send_message(message.chat.id, "⏳ Генерация видео...")
    try:
        video_data = generate_video(prompt)
        bot.send_video(message.chat.id, video=video_data)
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Произошла ошибка при генерации видео: {e}")

if __name__ == "__main__":
    bot.infinity_polling()