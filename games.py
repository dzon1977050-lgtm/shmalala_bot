import random
import sqlite3
from datetime import datetime
from aiogram import types, Bot

# Крокодил
async def start_game(message: types.Message, bot: Bot):
    conn = sqlite3.connect('bot_database.db')
    c = conn.cursor()
    
    # Проверяем, не идёт ли уже игра
    c.execute("SELECT * FROM games WHERE chat_id = ? AND active = 1", (message.chat.id,))
    if c.fetchone():
        await message.reply("В чате уже идёт игра! 🎮")
        conn.close()
        return
    
    words = ["крокодил", "слон", "робот", "пицца", "самолёт", "кофе", "гитара", "радуга"]
    word = random.choice(words)
    
    c.execute("INSERT INTO games (chat_id, game_type, active, word, started_at) VALUES (?, ?, ?, ?, ?)",
              (message.chat.id, "crocodile", 1, word, datetime.now()))
    conn.commit()
    conn.close()
    
    await message.reply(
        f"🎮 **Крокодил!**\nЯ загадал слово. Твоя задача — объяснить его другим участникам, не называя само слово.\n"
        f"*Слово из {len(word)} букв*",
        parse_mode="Markdown"
    )

# Дуэли
async def duel_command(message: types.Message, bot: Bot):
    if not message.reply_to_message:
        await message.reply("Чтобы вызвать на дуэль, ответь на сообщение противника командой /duel")
        return
    
    opponent = message.reply_to_message.from_user
    if opponent.is_bot:
        await message.reply("С ботом нельзя дуэль! Я пацифист 🤖✌️")
        return
    
    questions = [
        "Сколько будет 2+2?",
        "Столица Франции?",
        "Сколько дней в феврале в високосный год?",
        "Кто написал 'Война и мир'?"
    ]
    question = random.choice(questions)
    
    await message.reply(
        f"⚔️ **Дуэль!**\n{message.from_user.first_name} против {opponent.first_name}\n\n"
        f"Вопрос: {question}\nКто первый ответит — тот победил!"
    )

# Пара дня
async def couple_command(message: types.Message, bot: Bot):
    # Получаем активных участников
    admins = await bot.get_chat_administrators(message.chat.id)
    members = [admin.user for admin in admins if not admin.user.is_bot]
    
    if len(members) < 2:
        await message.reply("В чате недостаточно активных участников для выбора пары 😢")
        return
    
    couple = random.sample(members, 2)
    
    # Сохраняем в БД
    conn = sqlite3.connect('bot_database.db')
    c = conn.cursor()
    c.execute("INSERT INTO couples (chat_id, user1_id, user2_id, date) VALUES (?, ?, ?, ?)",
              (message.chat.id, couple[0].id, couple[1].id, datetime.now().date()))
    conn.commit()
    conn.close()
    
    await message.reply(
        f"💑 **Пара дня!**\n"
        f"Сегодняшняя пара: {couple[0].first_name} и {couple[1].first_name}\n"
        f"Поздравляем! 🎉"
    )