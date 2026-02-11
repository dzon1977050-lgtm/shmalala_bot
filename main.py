import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import BOT_TOKEN
from database import init_db, add_karma, get_top_karma
from ai_chat import get_ai_response
from games import *
from fact_check import check_fact
import random

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Инициализация БД
init_db()

# ================ КОМАНДА START ================
@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    text = """Привет, меня зовут **Shmalala** — Чат-бот создающий настроение в любом чате!

Добавь меня в чат с друзьями или коллегами и я начну развлекать вас и создавать настроение праздника :)

**Что я умею:**
1. 🎭 Общаться с помощью нейросети
2. 📚 Рассказывать факты и истории
3. 👋 Приветствовать новичков и ставить карму
4. 🏆 Показывать топы и рейтинги
5. 🎮 Играть в Крокодила, дуэли, выбирать пару дня
6. 🔍 Проверять достоверность информации

/help — все команды"""
    await message.answer(text, parse_mode="Markdown")

# ================ КОМАНДА HELP ================
@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    text = """📋 **Все команды бота:**

🎭 **Общение:**
• @botname [вопрос] — спроси меня о чём угодно
• /fact — случайный интересный факт
• /story — короткая история от нейросети

🏆 **Карма и рейтинги:**
• + — поставить плюсик (ответом на сообщение)
• /karma — моя карма
• /top — топ 10 пользователей

🎮 **Игры:**
• /crocodile — начать игру в Крокодила
• /duel @user — вызвать на дуэль
• /couple — выбрать пару дня

🔍 **Полезное:**
• /factcheck [утверждение] — проверить факт

✨ **Админам:**
• /set_welcome — приветствие для новичков"""
    await message.answer(text, parse_mode="Markdown")

# ================ AI ОБЩЕНИЕ ================
@dp.message(F.chat.type.in_({"group", "supergroup"}))
async def ai_chat(message: types.Message):
    # Отвечаем только если бота упомянули
    if f"@{bot.id}" in message.text or bot.user in message.entities:
        prompt = message.text.replace(f"@{bot.id}", "").strip()
        response = await get_ai_response(prompt, message.chat.id)
        await message.reply(response)

# ================ КАРМА (ПЛЮСИКИ) ================
@dp.message(F.reply_to_message, F.text == "+")
async def plus_karma(message: types.Message):
    if not message.reply_to_message.from_user.is_bot:
        target_user = message.reply_to_message.from_user
        add_karma(target_user.id, message.chat.id, 1)
        await message.reply(f"⭐ {target_user.first_name} получил +1 к карме!")

@dp.message(Command("karma"))
async def show_karma(message: types.Message):
    if message.reply_to_message:
        user = message.reply_to_message.from_user
    else:
        user = message.from_user
    
    karma = get_top_karma(message.chat.id, 1000)  # костыль, нужно сделать отдельный запрос
    user_karma = next((k for uid, k in karma if uid == user.id), 0)
    await message.reply(f"⭐ Карма {user.first_name}: **{user_karma}**", parse_mode="Markdown")

@dp.message(Command("top"))
async def show_top(message: types.Message):
    top_users = get_top_karma(message.chat.id, 10)
    if not top_users:
        await message.reply("Пока нет статистики в этом чате 🥺")
        return
    
    text = "🏆 **Топ 10 по карме:**\n\n"
    for i, (user_id, karma) in enumerate(top_users, 1):
        try:
            user = await bot.get_chat_member(message.chat.id, user_id)
            name = user.user.first_name
        except:
            name = f"Пользователь {user_id}"
        text += f"{i}. {name} — {karma} ⭐\n"
    
    await message.reply(text, parse_mode="Markdown")

# ================ ИГРЫ ================
@dp.message(Command("crocodile"))
async def start_crocodile(message: types.Message):
    await start_game(message, bot)

@dp.message(Command("duel"))
async def start_duel(message: types.Message):
    await duel_command(message, bot)

@dp.message(Command("couple"))
async def couple_of_day(message: types.Message):
    await couple_command(message, bot)

# ================ ФАКТЫ И ИСТОРИИ ================
@dp.message(Command("fact"))
async def random_fact(message: types.Message):
    facts = [
        "Бананы — это ягоды, а клубника — нет 🍌",
        "У осьминога три сердца 🐙",
        "В Швейцарии запрещено держать только одну морскую свинку — им нужна компания 🐹",
        "Самый короткий каламбур в истории: «— Почему вы смеетесь? — А вот не скажу!»",
        "Кошки не чувствуют сладкого вкуса 🐱"
    ]
    await message.reply(random.choice(facts))

@dp.message(Command("story"))
async def short_story(message: types.Message):
    prompt = "Напиши очень короткую смешную историю из жизни, 2-3 предложения"
    story = await get_ai_response(prompt, message.chat.id)
    await message.reply(story)

# ================ ПРОВЕРКА ФАКТОВ ================
@dp.message(Command("factcheck"))
async def fact_check_command(message: types.Message):
    claim = message.text.replace("/factcheck", "").strip()
    if not claim:
        await message.reply("Напиши утверждение для проверки, например:\n/factcheck Правда ли, что банан — это ягода?")
        return
    
    result = await check_fact(claim)
    await message.reply(result, parse_mode="Markdown")

# ================ ПРИВЕТСТВИЕ НОВИЧКОВ ================
@dp.message(F.new_chat_members)
async def welcome_new_member(message: types.Message):
    for new_member in message.new_chat_members:
        if new_member.id == bot.id:
            await message.reply("Всем привет! Я ваш новый развлекательный бот 🤖\nНапишите /help для списка команд")
        else:
            await message.reply(
                f"👋 Привет, {new_member.first_name}!\n"
                f"Нажми кнопку, чтобы подтвердить, что ты человек:",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="✅ Я человек", callback_data=f"verify_{new_member.id}")]
                ])
            )

@dp.callback_query(F.data.startswith("verify_"))
async def verify_callback(callback: types.CallbackQuery):
    user_id = int(callback.data.split("_")[1])
    if callback.from_user.id == user_id:
        await callback.message.edit_text(f"✅ {callback.from_user.first_name} подтверждён! Добро пожаловать в чат!")
        add_karma(user_id, callback.message.chat.id, 3)  # +3 за верификацию
    else:
        await callback.answer("Это не твоя кнопка!", show_alert=True)

# ================ ЗАПУСК ================
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())