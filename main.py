# main.py

import asyncio
import logging
import sys
import os
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiohttp import web
from config import BOT_TOKEN
from handlers import lobby_handlers, game_handlers

# Dummy Web Server for Render (Health Check)
async def health_check(request):
    return web.Response(text="Bot is running!")

async def start_web_server():
    app = web.Application()
    app.router.add_get('/', health_check)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', int(os.getenv("PORT", 8080)))
    await site.start()

async def main():
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    
    # Start Web Server for Render
    await start_web_server()
    
    if not BOT_TOKEN:
        print("Error: BOT_TOKEN not found in .env")
        return

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    
    # Register Routers
    dp.include_router(lobby_handlers.router)
    dp.include_router(game_handlers.router)
    
    print("🤖 Mafia Bot Started! Press Ctrl+C to stop.")
    
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        if sys.platform == 'win32':
             asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot stopped.")
