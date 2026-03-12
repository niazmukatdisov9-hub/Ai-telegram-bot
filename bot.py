import asyncio
import requests

from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import Command

from groq import Groq

BOT_TOKEN = "ТВОЙ_TELEGRAM_TOKEN"
GROQ_API_KEY = "ТВОЙ_GROQ_API_KEY"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

client = Groq(api_key=GROQ_API_KEY)

memory = {}
languages = {}

MAX_MEMORY = 1000


menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="💬 Новый чат"), KeyboardButton(text="🧹 Очистить память")],
        [KeyboardButton(text="🌍 Язык"), KeyboardButton(text="🎨 Создать изображение")],
        [KeyboardButton(text="🎬 Идея видео"), KeyboardButton(text="❓ Помощь")]
    ],
    resize_keyboard=True
)


lang_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🇷🇺 Русский")],
        [KeyboardButton(text="🇬🇧 English")],
        [KeyboardButton(text="🇨🇳 中文")]
    ],
    resize_keyboard=True
)


@dp.message(Command("start"))
async def start(message: Message):

    memory[message.from_user.id] = []
    languages[message.from_user.id] = "ru"

    await message.answer(
        "Привет. Напиши сообщение.",
        reply_markup=menu
    )


@dp.message(F.text == "🌍 Язык")
async def language(message: Message):

    await message.answer(
        "Выберите язык:",
        reply_markup=lang_menu
    )


@dp.message(F.text == "🇷🇺 Русский")
async def set_ru(message: Message):

    languages[message.from_user.id] = "ru"
    await message.answer("Язык установлен.", reply_markup=menu)


@dp.message(F.text == "🇬🇧 English")
async def set_en(message: Message):

    languages[message.from_user.id] = "en"
    await message.answer("Language set.", reply_markup=menu)


@dp.message(F.text == "🇨🇳 中文")
async def set_cn(message: Message):

    languages[message.from_user.id] = "cn"
    await message.answer("语言已设置", reply_markup=menu)


@dp.message(F.text == "💬 Новый чат")
async def new_chat(message: Message):

    memory[message.from_user.id] = []
    await message.answer("Новый диалог начат.")


@dp.message(F.text == "🧹 Очистить память")
async def clear_memory(message: Message):

    memory[message.from_user.id] = []
    await message.answer("История очищена.")


@dp.message(F.text == "❓ Помощь")
async def help_cmd(message: Message):

    await message.answer(
        "Функции бота:\n\n"
        "💬 Новый чат\n"
        "🧹 Очистить память\n"
        "🌍 Выбор языка\n"
        "🎨 Генерация изображений\n"
        "🎬 Идеи для видео"
    )


@dp.message(F.text == "🎨 Создать изображение")
async def image_info(message: Message):

    await message.answer(
        "Напиши описание изображения.\n\n"
        "Пример:\n"
        "футуристический город ночью"
    )


@dp.message(F.text == "🎬 Идея видео")
async def video_idea(message: Message):

    await message.answer(
        "Напиши тему видео.\n\n"
        "Я сгенерирую идею и сценарий."
    )


@dp.message()
async def chat(message: Message):

    user_id = message.from_user.id

    if user_id not in memory:
        memory[user_id] = []

    memory[user_id].append({
        "role": "user",
        "content": message.text
    })

    memory[user_id] = memory[user_id][-MAX_MEMORY:]

    await bot.send_chat_action(message.chat.id, "typing")

    try:

        lang = languages.get(user_id, "ru")

        if lang == "ru":
            system = "Отвечай кратко и понятно на русском."
        elif lang == "en":
            system = "Answer clearly in English."
        else:
            system = "用中文回答"

        messages = [{"role": "system", "content": system}] + memory[user_id]

        response = client.chat.completions.create(
            model="llama-3.1-70b-versatile",
            messages=messages
        )

        answer = response.choices[0].message.content

        memory[user_id].append({
            "role": "assistant",
            "content": answer
        })

        await message.answer(answer)

    except Exception as e:

        await message.answer("Ошибка: " + str(e))


async def main():

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
