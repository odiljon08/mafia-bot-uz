# config.py

import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

# Game Configuration
MIN_PLAYERS = 4
MAX_PLAYERS = 10  # Configurable default

# Timeouts (in seconds)
NIGHT_TIME = 60
DAY_DISCUSSION_TIME = 90
VOTING_TIME = 45

# Emojis & Text Assets
class Emojis:
    MAFIA = "🕵️"
    DOCTOR = "🛡️"
    SHERIFF = "🔍"
    CIVILIAN = "👤"
    
    DAY = "☀️"
    NIGHT = "🌙"
    VOTE = "🗳️"
    DEAD = "💀"
    WIN = "🏆"
    JOIN = "➕"
    START = "🚀"

class Roles:
    MAFIA = "Mafiya"
    DOCTOR = "Shifokor"
    SHERIFF = "Komissar"
    CIVILIAN = "Fuqaro"

class Messages:
    WELCOME_GROUP = (
        f"{Emojis.MAFIA} *MAFIYA BOT ISHGA TUSHDI*\n\n"
        "Yangi o'yin boshlash uchun /newgame ni bosing.\n"
        "O'ynash uchun hamma /join ni bosishi kerak.\n"
        "Rollarni olish uchun botga shaxsiy xat yozib qo'yishingiz shart!"
    )
    WELCOME_PRIVATE = (
        "Siz botni ishga tushirdingiz! ✅\n"
        "Endi guruhga qaytib, /join tugmasini bosing."
    )
    GAME_CREATED = (
        f"{Emojis.MAFIA} *YANGI O'YIN YARATILDI!* {Emojis.MAFIA}\n\n"
        "Qo'shilish uchun pastdagi tugmani bosing!\n"
        f"Kamida {MIN_PLAYERS} ta o'yinchi kerak."
    )
    ROLE_SENT = "Sizning roliz shaxsiy xabarda yuborildi! 🤫"
    ROLE_FAIL = "⚠️ Sizga xabar yubora olmadim! Iltimos, avval menga start bosing: @{bot_username}"
