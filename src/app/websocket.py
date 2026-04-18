import asyncio
import time
import uuid
from typing import Any

from fastapi import APIRouter
from starlette.websockets import WebSocket, WebSocketDisconnect

from src.service.game_service import matchmaking_lock, waiting_players, create_game, active_games
from src.service.timer_service import start_timer
from src.utils.game_util import check_winner

router = APIRouter()

@router.websocket("/ws")
async def run_game(ws: WebSocket)-> Any:
    await ws.accept()
    print("ws connected")
    data = await ws.receive_json()

    async with matchmaking_lock:
        mode=data.get("mode","normal")
        queue=waiting_players[mode]
        if len(queue) > 0:
            print(f"waiting players count: {len(queue)}")
            opponent=queue.pop(0)
            game_id: str= str(uuid.uuid4())
            game=create_game(game_id,ws,opponent,mode)
            active_games[game_id]=game
            await ws.send_json({"type":"start","symbol":"X","game_id":game_id,"mode": mode})
            await opponent.send_json({"type": "start", "symbol": "O", "game_id": game_id,"mode":mode})
            if mode=="timer":
              asyncio.create_task(start_timer(game_id))
        else:
            queue.append(ws)
            await ws.send_json({"type":"waiting"})
    try:
        while True:
            data = await ws.receive_json()
            game_id = data["game_id"]
            position=data["position"]

            symbol = None
            game=active_games.get(game_id)
            if not game:
                continue
            if position < 0 or position > 8:
                continue
            for smbl,websocket in game["Players"].items():
                if websocket==ws:
                    symbol =smbl

            if symbol is None:
                continue

            if game["turn"]!=symbol:
                continue
            board=game["board"]

            if board[position]!="":
                continue

            board[position]=symbol
            game["turn"]="X" if symbol=='O' else 'O'

            winner = check_winner(board)
            print(winner)

            if "" not in board and not winner:
                winner = "draw"

            game["last_move_time"] = time.time()
            for player_ws in game["Players"].values():
               try:
                 await player_ws.send_json({
                    "type": "update",
                    "board": board,
                    "winner": winner,
                    "next_turn": game["turn"]
                 })
               except Exception:
                  print("connection disconnected when sending message")
            if winner:
                del active_games[game_id]
    except WebSocketDisconnect:
        print("WebSocket disconnected")
        for q in waiting_players.values():
            if ws in q:
                q.remove(ws)

        for game_id, game in list(active_games.items()):
            if ws in game["Players"].values():
                del active_games[game_id]
