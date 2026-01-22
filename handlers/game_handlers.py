# handlers/game_handlers.py

import asyncio
from aiogram import Router, types, F, Bot
from aiogram.filters import Command
from aiogram.exceptions import TelegramForbiddenError
from config import Roles, Emojis, NIGHT_TIME, DAY_DISCUSSION_TIME, VOTING_TIME
from core.game_manager import game_manager
from core.game import GamePhase

router = Router()

async def start_game_loop(chat_id: int, bot: Bot):
    """
    The main Async Loop that drives the game phases.
    """
    game = game_manager.get_game(chat_id)
    if not game: return

    # --- NIGHT PHASE ---
    game.phase = GamePhase.NIGHT
    await bot.send_message(chat_id, f"{Emojis.NIGHT} *TUN YO'KDI* {Emojis.NIGHT}\nHamma uxlamoqda... Maxsus rollar, shaxsiy xabarlaringizni tekshiring!", parse_mode="Markdown")
    
    # Send PMs
    # Mafia
    mafia_list = game.get_role_players(Roles.MAFIA)
    alive_players = game.get_alive_players()
    
    # Helper to build target keyboard
    def get_target_kb(action_prefix):
        buttons = []
        for p in alive_players:
            buttons.append([types.InlineKeyboardButton(text=p.name, callback_data=f"{action_prefix}:{chat_id}:{p.user_id}")])
        return types.InlineKeyboardMarkup(inline_keyboard=buttons)

    for p in mafia_list:
        try:
            await bot.send_message(p.user_id, f"🕵️ Siz MAFIYASIZ. Kimni o'ldiramiz?", reply_markup=get_target_kb("night_kill"))
        except TelegramForbiddenError:
             pass # Failed to send PM

    # Doctor
    for p in game.get_role_players(Roles.DOCTOR):
        try:
            await bot.send_message(p.user_id, f"🛡️ Siz SHIFOKORSIZ. Kimni davolaysiz?", reply_markup=get_target_kb("night_heal"))
        except: pass

    # Sheriff
    for p in game.get_role_players(Roles.SHERIFF):
        try:
            await bot.send_message(p.user_id, f"🔍 Siz KOMISSARSIZ. Kimni tekshiramiz?", reply_markup=get_target_kb("night_check"))
        except: pass
        
    await asyncio.sleep(NIGHT_TIME)
    
    # --- DAY PHASE ---
    game.phase = GamePhase.DAY
    events = game.process_night_actions()
    
    day_msg = f"{Emojis.DAY} *TONG OTDI* {Emojis.DAY}\n\n"
    if events:
        day_msg += "\n".join(events)
    else:
        day_msg += "Tun tinch o'tdi."
    
    await bot.send_message(chat_id, day_msg, parse_mode="Markdown")
    
    # Check Win after Night
    winner = game.check_win_condition()
    if winner:
        return await end_game(chat_id, bot, winner)
        
    await bot.send_message(chat_id, f"🗣️ *MUHOKAMA VAQTI* ({DAY_DISCUSSION_TIME}s)\nMafiya kimligini aniqlang!", parse_mode="Markdown")
    await asyncio.sleep(DAY_DISCUSSION_TIME)
    
    # --- VOTING PHASE ---
    game.phase = GamePhase.VOTING
    game.reset_daily_stats() # Clear previous votes
    
    vote_kb_buttons = []
    # Everyone alive is a candidate
    alive = game.get_alive_players()
    for p in alive:
        vote_kb_buttons.append([types.InlineKeyboardButton(text=f"{Emojis.VOTE} {p.name}", callback_data=f"vote:{chat_id}:{p.user_id}")])
    
    vote_kb = types.InlineKeyboardMarkup(inline_keyboard=vote_kb_buttons)
    
    await bot.send_message(chat_id, f"{Emojis.VOTE} *OVOZ BERISH BOSHLANDI* ({VOTING_TIME}s)\nO'yinchini chiqarib yuborish uchun tugmani bosing!", reply_markup=vote_kb, parse_mode="Markdown")
    await asyncio.sleep(VOTING_TIME)
    
    # Resolve Vote
    eliminated = game.resolve_voting_elimination()
    if eliminated:
        await bot.send_message(chat_id, f"{Emojis.DEAD} *{eliminated.name}* ovoz berish yo'li bilan chetlatildi!\nRoli: ||{eliminated.role}||", parse_mode="MarkdownV2")
    else:
        await bot.send_message(chat_id, "🤝 Hech kim o'yindan chetlatilmadi (teng ovoz yoki ovoz yo'q).")
        
    # Check Win after Vote
    winner = game.check_win_condition()
    if winner:
        return await end_game(chat_id, bot, winner)
        
    # Valid game continues -> Loop back to Night
    await start_game_loop(chat_id, bot)

async def end_game(chat_id, bot, winner):
    game = game_manager.get_game(chat_id)
    if not game: return
    game.phase = GamePhase.FINISHED
    
    # Reveal all
    summary = f"{Emojis.WIN} *O'YIN TUGADI!* {Emojis.WIN}\n\nG'olib: *{winner}*\n\nRollar:\n"
    for p in game.players.values():
         summary += f"- {p.name}: {p.role}\n"
         
    await bot.send_message(chat_id, summary, parse_mode="Markdown")
    game_manager.delete_game(chat_id)

@router.message(Command("begin"))
async def cmd_begin(message: types.Message, bot: Bot):
    # Admin manual start
    await cmd_begin_internal(message.chat.id, bot)

async def cmd_begin_internal(chat_id: int, bot: Bot):
    game = game_manager.get_game(chat_id)
    
    if not game: return await bot.send_message(chat_id, "O'yin yaratilmagan.")
    if game.phase != GamePhase.LOBBY: return await bot.send_message(chat_id, "O'yin allaqachon faol.")
    
    success = game.start_game()
    if not success:
        return await bot.send_message(chat_id, f"O'yinchilar yetarli emas! Kamida 4 kishi kerak.")
        
    # Send roles silently
    failed_pms = []
    for p in game.players.values():
        try:
            await bot.send_message(p.user_id, f"🤫 Sizning Maxfiy Rolingiz: *{p.role}*", parse_mode="Markdown")
        except:
            failed_pms.append(p.name)
            
    if failed_pms:
        await bot.send_message(chat_id, f"⚠️ Diqqat: Quyidagilarga xabar yuborib bo'lmadi: {', '.join(failed_pms)}. Iltimos, botga start bosing!")
        
    await bot.send_message(chat_id, f"{Emojis.MAFIA} *O'YIN BOSHLANDI* {Emojis.MAFIA}\nRollar tarqatildi!\nTun cho'kmoqda...", parse_mode="Markdown")
    
    # Trigger Async Loop
    asyncio.create_task(start_game_loop(chat_id, bot))

# --- Night Callbacks ---
@router.callback_query(F.data.startswith("night_kill:"))
async def on_mafia_kill(call: types.CallbackQuery):
    # data: night_kill:chat_id:target_id
    _, chat_id, target_id = call.data.split(":")
    game = game_manager.get_game(int(chat_id))
    if not game or game.phase != GamePhase.NIGHT: return await call.answer("Vaqt tugadi!")
    
    game.mafia_target = int(target_id)
    await call.answer("Nishon tanlandi 🔫")
    await call.message.edit_text("Nishon tanlandi.")

@router.callback_query(F.data.startswith("night_heal:"))
async def on_doc_heal(call: types.CallbackQuery):
    _, chat_id, target_id = call.data.split(":")
    game = game_manager.get_game(int(chat_id))
    if not game or game.phase != GamePhase.NIGHT: return await call.answer("Vaqt tugadi!")
    
    game.doctor_target = int(target_id)
    await call.answer("Bemor qutqarildi 🏥")
    await call.message.edit_text("Bemor qutqarildi.")

@router.callback_query(F.data.startswith("night_check:"))
async def on_sheriff_check(call: types.CallbackQuery):
    _, chat_id, target_id = call.data.split(":")
    game = game_manager.get_game(int(chat_id))
    if not game or game.phase != GamePhase.NIGHT: return await call.answer("Vaqt tugadi!")
    
    target = game.get_player(int(target_id))
    is_mafia = (target.role == Roles.MAFIA)
    
    result = "MAFIYA 🛑" if is_mafia else "Toza ✅"
    await call.answer(f"Tekshiruv Natijasi: {result}", show_alert=True)
    await call.message.edit_text(f"Tekshiruv yakunlandi: {target.name} - {result}")

# --- Day Callbacks ---
@router.callback_query(F.data.startswith("vote:"))
async def on_vote(call: types.CallbackQuery):
    _, chat_id, target_id = call.data.split(":")
    game = game_manager.get_game(int(chat_id))
    if not game or game.phase != GamePhase.VOTING: return await call.answer("Ovoz berish yopilgan!")
    
    player = game.get_player(call.from_user.id)
    if not player or not player.is_alive:
        return await call.answer("Siz o'lgansiz yoki o'yinda emassiz.", show_alert=True)
        
    game.register_vote(call.from_user.id, int(target_id))
    await call.answer(f"Ovoz berildi: {game.get_player(int(target_id)).name}")
