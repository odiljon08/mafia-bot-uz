# handlers/lobby_handlers.py

import asyncio
from aiogram import Router, types, F, Bot
from aiogram.filters import Command
from config import Messages, Emojis, MIN_PLAYERS
from core.game_manager import game_manager
from core.game import GamePhase

router = Router()

async def attempt_start_game(chat_id: int, bot: Bot):
    game = game_manager.get_game(chat_id)
    if not game or game.phase != GamePhase.LOBBY:
        return

    # Cancel timer if running
    if game.lobby_timer:
        game.lobby_timer.cancel()
        game.lobby_timer = None

    if len(game.players) < MIN_PLAYERS:
        await bot.send_message(chat_id, f"⚠️ O'yinchilar yetarli emas (kamida {MIN_PLAYERS} kishi). O'yin bekor qilindi.")
        game_manager.delete_game(chat_id)
        return

    # Start Game Logic
    # We need to call the start logic from game_handlers. 
    # To avoid circular imports at top-level, we import inside function.
    from handlers.game_handlers import cmd_begin_internal
    await cmd_begin_internal(chat_id, bot)


async def lobby_timer_loop(chat_id: int, bot: Bot, duration: int):
    try:
        # Wait for the duration
        for i in range(duration, 0, -10):
            # Optional: Notify every 10 seconds? No, too spammy.
            # Just wait.
            await asyncio.sleep(10)
            
        # Time's up
        await bot.send_message(chat_id, "⏳ Vaqt tugadi! O'yinni boshlashga urinmoqdaman...")
        await attempt_start_game(chat_id, bot)
        
    except asyncio.CancelledError:
        # Timer was stopped (e.g. by /endreg or /plustime)
        pass

@router.message(Command("start"))
async def cmd_start(message: types.Message):
    if message.chat.type == "private":
        await message.answer(Messages.WELCOME_PRIVATE)
    else:
        await message.answer(Messages.WELCOME_GROUP, parse_mode="Markdown")

@router.message(Command("newgame"))
async def cmd_newgame(message: types.Message, bot: Bot):
    if message.chat.type == "private":
        return await message.answer("Bu buyruqni guruhda ishlating!")
    
    chat_id = message.chat.id
    current_game = game_manager.get_game(chat_id)
    
    if current_game and current_game.phase != GamePhase.FINISHED and current_game.phase != GamePhase.LOBBY:
        return await message.answer(f"O'yin allaqachon boshlangan! {Emojis.MAFIA}")
    
    # Create new game
    game = game_manager.create_game(chat_id)
    
    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text=f"{Emojis.JOIN} O'yinga qo'shilish", callback_data="join_game")]
    ])
    
    await message.answer(
        f"{Messages.GAME_CREATED}\n"
        f"⏳ Ro'yxatdan o'tish uchun **30 soniya** vaqt berildi!\n"
        f"Yakunlash uchun: /endreg\n"
        f"Vaqt qo'shish uchun: /plustime",
        reply_markup=kb, 
        parse_mode="Markdown"
    )
    
    # Start Timer (30s)
    game.lobby_timer = asyncio.create_task(lobby_timer_loop(chat_id, bot, 30))

@router.message(Command("endreg"))
async def cmd_endreg(message: types.Message, bot: Bot):
    chat_id = message.chat.id
    game = game_manager.get_game(chat_id)
    
    if not game or game.phase != GamePhase.LOBBY:
        return await message.answer("Hozir ro'yxatga olish jarayoni ketmayapti.")
        
    await message.answer("🛑 Ro'yxatdan o'tish majburiy to'xtatildi.")
    await attempt_start_game(chat_id, bot)

@router.message(Command("plustime"))
async def cmd_plustime(message: types.Message, bot: Bot):
    chat_id = message.chat.id
    game = game_manager.get_game(chat_id)
    
    if not game or game.phase != GamePhase.LOBBY:
        return await message.answer("Hozir ro'yxatga olish jarayoni ketmayapti.")
        
    # Cancel old timer
    if game.lobby_timer:
        game.lobby_timer.cancel()
        
    # Start new timer (add 30s)
    game.lobby_timer = asyncio.create_task(lobby_timer_loop(chat_id, bot, 30))
    await message.answer("⏳ Vaqt +30 soniyaga uzaytirildi!")

@router.callback_query(F.data == "join_game")
async def on_join_click(callback: types.CallbackQuery):
    chat_id = callback.message.chat.id
    user = callback.from_user
    game = game_manager.get_game(chat_id)
    
    if not game:
        return await callback.answer("Faol o'yin topilmadi.", show_alert=True)
    if game.phase != GamePhase.LOBBY:
        return await callback.answer("O'yin allaqachon boshlanib bo'lgan!", show_alert=True)
    
    success = game.add_player(user.id, user.first_name)
    if success:
        current_count = len(game.players)
        await callback.answer(f"Siz qo'shildingiz! ({current_count} kishi)")
        
        # Update text (keep buttons)
        txt = (
            f"{Messages.GAME_CREATED}\n\n"
            f"👥 **O'yinchilar ({current_count})**:\n" + 
            "\n".join([f"- {p.name}" for p in game.players.values()])
        )
        try:
            await callback.message.edit_text(txt, reply_markup=callback.message.reply_markup, parse_mode="Markdown")
        except:
             pass # content same error check
    else:
        await callback.answer("Siz allaqachon ro'yxatdasiz!", show_alert=True)

@router.message(Command("players"))
async def cmd_players(message: types.Message):
    game = game_manager.get_game(message.chat.id)
    if not game:
        return await message.answer("O'yin mavjud emas.")
    
    txt = f"👥 **O'yinchilar ({len(game.players)})**:\n" + "\n".join([f"- {p.name} {'(Tirik)' if p.is_alive else '(O\'lik)'}" for p in game.players.values()])
    await message.answer(txt, parse_mode="Markdown")
