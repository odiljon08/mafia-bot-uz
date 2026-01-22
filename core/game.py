# core/game.py

import random
import asyncio
from enum import Enum
from typing import Dict, List, Optional
from config import Roles, Emojis, MIN_PLAYERS
from core.player import Player

class GamePhase(Enum):
    LOBBY = "LOBBY"
    NIGHT = "NIGHT"
    DAY = "DAY"
    VOTING = "VOTING"
    FINISHED = "FINISHED"

class Game:
    def __init__(self, chat_id: int):
        self.chat_id = chat_id
        self.phase = GamePhase.LOBBY
        self.players: Dict[int, Player] = {} # user_id -> Player
        self.winner = None
        
        # Night Action Storage
        self.mafia_target: Optional[int] = None # user_id of victim
        self.doctor_target: Optional[int] = None # user_id of patient
        self.sheriff_target: Optional[int] = None # user_id of suspect
        
        self.lobby_timer: Optional[asyncio.Task] = None # Task for auto-start
        
    def add_player(self, user_id: int, name: str) -> bool:
        if self.phase != GamePhase.LOBBY:
            return False
        if user_id in self.players:
            return True # Already joined
        self.players[user_id] = Player(user_id, name)
        return True

    def remove_player(self, user_id: int):
        if user_id in self.players:
            del self.players[user_id]

    def get_player(self, user_id: int) -> Optional[Player]:
        return self.players.get(user_id)

    def distribute_roles(self):
        """
        4-5 players -> 1 Mafia
        6-7 players -> 2 Mafia
        8+ players -> 1/3 Mafia (rounded down)
        Always 1 Doc, 1 Sheriff (if players >= 5), rest Civilians.
        Simplified for stability:
        4 pl: 1 M, 1 D, 2 C
        5 pl: 1 M, 1 D, 1 S, 2 C
        6 pl: 2 M, 1 D, 1 S, 2 C
        """
        player_ids = list(self.players.keys())
        random.shuffle(player_ids)
        count = len(player_ids)
        
        num_mafia = 1
        if count >= 6:
            num_mafia = 2
        if count >= 9:
            num_mafia = 3
            
        # Assign Mafia
        for _ in range(num_mafia):
            uid = player_ids.pop()
            self.players[uid].role = Roles.MAFIA
            
        # Assign Doctor
        uid = player_ids.pop()
        self.players[uid].role = Roles.DOCTOR
        
        # Assign Sheriff (if enough players, e.g., 5+)
        if count >= 5:
            uid = player_ids.pop()
            self.players[uid].role = Roles.SHERIFF
            
        # Assign Civilians
        while player_ids:
            uid = player_ids.pop()
            self.players[uid].role = Roles.CIVILIAN

    def start_game(self) -> bool:
        if len(self.players) < MIN_PLAYERS:
            return False
        self.distribute_roles()
        self.phase = GamePhase.NIGHT
        return True

    def get_alive_players(self) -> List[Player]:
        return [p for p in self.players.values() if p.is_alive]
    
    def get_role_players(self, role: str) -> List[Player]:
        return [p for p in self.players.values() if p.role == role and p.is_alive]

    def process_night_actions(self) -> List[str]:
        """
        Resolves night actions.
        Returns a list of messages (e.g. who died).
        """
        events = []
        victim_id = self.mafia_target
        
        # Logic: If Doctor heals Victim, they survive.
        if victim_id:
            if victim_id == self.doctor_target:
                events.append(f"Kimdir hujumga uchradi, lekin omon qoldi! {Emojis.DOCTOR}")
            else:
                victim = self.players.get(victim_id)
                if victim:
                    victim.is_alive = False
                    events.append(f"{Emojis.DEAD} {victim.name} tunda o'ldirildi.")
        else:
             events.append("Tahlil: Tun tinch o'tdi. Hech kim jabrlanmadi.")

        # Reset actions
        self.mafia_target = None
        self.doctor_target = None
        self.sheriff_target = None
        for p in self.players.values():
            p.reset_night_action()

        return events

    def register_vote(self, voter_id: int, target_id: int):
        # Allow chaning vote? For now simple append logic, but ideally unique per voter.
        # In this simple engine, we assume the handler manages 'one vote per person' by disable buttons or check logic.
        target = self.players.get(target_id)
        if target:
            target.votes_received += 1

    def resolve_voting_elimination(self) -> Optional[Player]:
        """
        Returns eliminated player or None if tie/no votes.
        """
        alive = self.get_alive_players()
        if not alive:
            return None
        
        # Find max votes
        candidates = sorted(alive, key=lambda p: p.votes_received, reverse=True)
        if not candidates:
            return None
            
        top = candidates[0]
        # Check for tie
        if len(candidates) > 1 and candidates[1].votes_received == top.votes_received:
            return None # Tie, nobody dies
            
        if top.votes_received == 0:
            return None # No one voted
            
        top.is_alive = False
        return top

    def reset_daily_stats(self):
        for p in self.players.values():
            p.reset_votes()

    def check_win_condition(self) -> Optional[str]:
        """
        Returns 'Mafia' or 'Civilians' or None
        """
        alive_mafia = len([p for p in self.players.values() if p.role == Roles.MAFIA and p.is_alive])
        alive_civilians = len([p for p in self.players.values() if p.role != Roles.MAFIA and p.is_alive])
        
        if alive_mafia == 0:
            return "Fuqarolar"
        if alive_mafia >= alive_civilians:
            return "Mafiya"
            
        return None
