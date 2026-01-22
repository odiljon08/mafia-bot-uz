# Telegram Mafia Bot 🕵️‍♂️

A fully functional Mafia Game Bot for Telegram, designed for Group Chats.

## Features
- **Group-Only Gameplay**: Play directly in your group chat.
- **Secret Roles**: Roles are sent via Private Messages (Mafia, Doctor, Sheriff, Civilian).
- **Automated Phases**: Night (Kill/Heal/Check) and Day (Discussion/Voting).
- **Inline Buttons**: smooth UI with Emoji support.
- **Multiple Games**: Supports concurrent games in different groups.

## Architecture
- **Core**: State machine (`Game` class) managing phases and players.
- **Handlers**:
    - `lobby_handlers.py`: Game creation and joining.
    - `game_handlers.py`: Async game loop handling timing and specific game phases.
- **Stack**: Python 3.10+ + `aiogram` 3.x.

## 🚀 Setup & Run

### A. Prerequisites
1. Python 3.10 or higher.
2. A Telegram Bot Token (from @BotFather).

### B. Installation
1. Clone or download this repository.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Configure Environment:
   - The `.env` file is already created.
   - Ensure `BOT_TOKEN` is set inside `.env`.

### C. Running the Bot
Run the main script:
```bash
python main.py
```

## 🎮 How to Play
1. **Add the Bot** to your Telegram Group.
2. **Start Privately**: Every player MUST send `/start` to the bot in a private chat (so it can send secret roles).
3. **Create Game**: In the group, send `/newgame`.
4. **Join**: Players click the **Join** button.
5. **Begin**: When ready (min 4 players), send `/begin`.
6. **Play**: Follow the bot's instructions for Night actions and Day voting.

## 📦 Deployment (Optional)
To keep the bot running 24/7, you can deploy it to a VPS or a cloud provider.
1. **Docker**: You can easily containerize this.
2. **Systemd**: On Linux, create a service file to keep `python main.py` running.

## 🛠 Project Structure
```
mafia_bot/
├── core/               # Game Logic
├── handlers/           # Telegram Interaction
├── main.py             # Entry Point
├── config.py           # Settings
└── .env                # Secrets
```
