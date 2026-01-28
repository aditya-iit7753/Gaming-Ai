from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database import SessionLocal
from db_config import Game, User  # Updated import to fetch Game and User from db_config
from auth import hash_password, verify_password
from Ai_engine import generate_game
import json

app = FastAPI()

# -------- Schemas --------
class UserCreate(BaseModel):
    username: str
    password: str

class GamePrompt(BaseModel):
    prompt: str
    user_id: int

# -------- Auth --------
@app.post("/signup")
def signup(data: UserCreate):
    db = SessionLocal()
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(400, "User already exists")

    user = User(
        username=data.username,
        password_hash=hash_password(data.password)
    )
    db.add(user)
    db.commit()
    return {"message": "User created"}

@app.post("/login")
def login(data: UserCreate):
    db = SessionLocal()
    user = db.query(User).filter(User.username == data.username).first()

    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Invalid credentials")

    return {"user_id": user.id, "username": user.username}

# -------- Game --------
@app.post("/generate-game")
def generate_game_api(data: GamePrompt):
    game_json = generate_game(data.prompt)
    game_config = json.loads(game_json)

    db = SessionLocal()
    game = Game(
        prompt=data.prompt,
        game_config=game_config,
        user_id=data.user_id
    )
    db.add(game)
    db.commit()

    return game_config

@app.get("/my-games/{user_id}")
def my_games(user_id: int):
    db = SessionLocal()
    games = db.query(Game).filter(Game.user_id == user_id).all()
    return [{"id": g.id, "prompt": g.prompt} for g in games]
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # restrict later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
