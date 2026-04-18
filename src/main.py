"""
Main Entry point for TicTacToe app.
"""

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from src.app.websocket import router

app=FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

