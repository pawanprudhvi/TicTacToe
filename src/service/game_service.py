import time
from asyncio import Lock
from typing import Dict, List

from starlette.websockets import WebSocket

from src.utils.game_util import create_board

waiting_players: Dict[str,List[WebSocket]]={
    "normal":[],
    "timer":[]
}
active_games = {}
matchmaking_lock = Lock()


def create_game(game_id: str,user: WebSocket,opponent: WebSocket,mode: str):
    return {
        "board":create_board(),
          "game_id": game_id,
          "mode": mode,
          "Players":
              { "X":user, "O":opponent },
          "turn": "X",
          "last_move_time":time.time()
          }