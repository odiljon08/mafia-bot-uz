# core/game_manager.py

from typing import Dict, Optional
from core.game import Game

class GameManager:
    def __init__(self):
        self.games: Dict[int, Game] = {}

    def get_game(self, chat_id: int) -> Optional[Game]:
        return self.games.get(chat_id)

    def create_game(self, chat_id: int) -> Game:
        # If game exists, overwrite or restart logic can be handled here. 
        # For now, we simply create new one.
        game = Game(chat_id)
        self.games[chat_id] = game
        return game

    def delete_game(self, chat_id: int):
        if chat_id in self.games:
            del self.games[chat_id]

game_manager = GameManager()
