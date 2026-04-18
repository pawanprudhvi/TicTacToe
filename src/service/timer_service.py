import asyncio
import time

from src.config import TURN_TIME
from src.service.game_service import active_games


async def start_timer(game_id: str):
    while True:
        await asyncio.sleep(1)
        game=active_games.get(game_id)
        if game is None:
            break
        elapsed_time=time.time()-game["last_move_time"]
        remaining_time = max(0, round(TURN_TIME - elapsed_time, 2))
        for player_ws in game["Players"].values():
            try:
                await player_ws.send_json({
                    "type": "tick",
                    "current_turn": game["turn"],
                    "time_left":remaining_time
                })
            except Exception as e:
                pass

        if remaining_time<=0:
            game["turn"]="O" if game["turn"]=="X" else "X"
            game["last_move_time"]=time.time()
            for ws in game["Players"].values():
                try:
                   await ws.send_json({
                        "type": "timeout",
                        "next_turn": game["turn"]
                    })
                except:
                    pass