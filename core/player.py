# core/player.py

class Player:
    def __init__(self, user_id: int, name: str):
        self.user_id = user_id
        self.name = name
        self.role = None
        self.is_alive = True
        self.votes_received = 0  # For day voting
        self.night_action_target = None # Who they targeted at night

    def __repr__(self):
        return f"<Player {self.name} ({self.role})>"

    def reset_votes(self):
        self.votes_received = 0

    def reset_night_action(self):
        self.night_action_target = None
