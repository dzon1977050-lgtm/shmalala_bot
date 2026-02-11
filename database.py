import sqlite3
from datetime import datetime

def init_db():
    conn = sqlite3.connect('bot_database.db')
    c = conn.cursor()
    
    # Карма пользователей
    c.execute('''CREATE TABLE IF NOT EXISTS karma
                 (user_id INTEGER, chat_id INTEGER, karma INTEGER DEFAULT 0,
                  PRIMARY KEY (user_id, chat_id))''')
    
    # Игры
    c.execute('''CREATE TABLE IF NOT EXISTS games
                 (chat_id INTEGER, game_type TEXT, active INTEGER, 
                  word TEXT, players TEXT, started_at TIMESTAMP)''')
    
    # Пары дня
    c.execute('''CREATE TABLE IF NOT EXISTS couples
                 (chat_id INTEGER, user1_id INTEGER, user2_id INTEGER, 
                  date TEXT)''')
    
    conn.commit()
    conn.close()

def add_karma(user_id, chat_id, value=1):
    conn = sqlite3.connect('bot_database.db')
    c = conn.cursor()
    c.execute('''INSERT INTO karma (user_id, chat_id, karma) 
                 VALUES (?, ?, ?)
                 ON CONFLICT(user_id, chat_id) 
                 DO UPDATE SET karma = karma + ?''',
              (user_id, chat_id, value, value))
    conn.commit()
    conn.close()

def get_top_karma(chat_id, limit=10):
    conn = sqlite3.connect('bot_database.db')
    c = conn.cursor()
    c.execute('''SELECT user_id, karma FROM karma 
                 WHERE chat_id = ? ORDER BY karma DESC LIMIT ?''',
              (chat_id, limit))
    result = c.fetchall()
    conn.close()
    return result