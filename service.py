from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_leaderboards(
    request: Request,
    db: Session,
):

    query = db.query(models.Leaderboards)

    leaderboards_all = query.all()
    leaderboards_all = (
        [new_data.to_dict() for new_data in leaderboards_all]
        if leaderboards_all
        else leaderboards_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboards_all": leaderboards_all},
    }
    return res


async def get_leaderboards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Leaderboards)
    query = query.filter(and_(models.Leaderboards.id == id))

    leaderboards_one = query.first()

    leaderboards_one = (
        (
            leaderboards_one.to_dict()
            if hasattr(leaderboards_one, "to_dict")
            else vars(leaderboards_one)
        )
        if leaderboards_one
        else leaderboards_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboards_one": leaderboards_one},
    }
    return res


async def post_leaderboards(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeaderboards,
):
    room_id: Union[int, float] = raw_data.room_id
    player_id: Union[int, float] = raw_data.player_id
    total_points: Union[int, float] = raw_data.total_points
    rank: Union[int, float] = raw_data.rank
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "rank": rank,
        "room_id": room_id,
        "player_id": player_id,
        "total_points": total_points,
        "updated_at_dt": updated_at_dt,
    }
    new_leaderboards = models.Leaderboards(**record_to_be_added)
    db.add(new_leaderboards)
    db.commit()
    db.refresh(new_leaderboards)
    leaderboards_inserted_record = new_leaderboards.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboards_inserted_record": leaderboards_inserted_record},
    }
    return res


async def get_players(
    request: Request,
    db: Session,
):

    query = db.query(models.Players)

    players_all = query.all()
    players_all = (
        [new_data.to_dict() for new_data in players_all] if players_all else players_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"players_all": players_all},
    }
    return res


async def get_players_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Players)
    query = query.filter(and_(models.Players.id == id))

    players_one = query.first()

    players_one = (
        (
            players_one.to_dict()
            if hasattr(players_one, "to_dict")
            else vars(players_one)
        )
        if players_one
        else players_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"players_one": players_one},
    }
    return res


async def post_players(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayers,
):
    username: str = raw_data.username
    avatar_id: Union[int, float] = raw_data.avatar_id
    is_guest: Union[int, float] = raw_data.is_guest
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_guest": is_guest,
        "username": username,
        "avatar_id": avatar_id,
        "created_at_dt": created_at_dt,
    }
    new_players = models.Players(**record_to_be_added)
    db.add(new_players)
    db.commit()
    db.refresh(new_players)
    players_inserted_record = new_players.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"players_inserted_record": players_inserted_record},
    }
    return res


async def get_game_rounds(
    request: Request,
    db: Session,
):

    query = db.query(models.GameRounds)

    game_rounds_all = query.all()
    game_rounds_all = (
        [new_data.to_dict() for new_data in game_rounds_all]
        if game_rounds_all
        else game_rounds_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_rounds_all": game_rounds_all},
    }
    return res


async def get_game_rounds_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameRounds)
    query = query.filter(and_(models.GameRounds.id == id))

    game_rounds_one = query.first()

    game_rounds_one = (
        (
            game_rounds_one.to_dict()
            if hasattr(game_rounds_one, "to_dict")
            else vars(game_rounds_one)
        )
        if game_rounds_one
        else game_rounds_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_rounds_one": game_rounds_one},
    }
    return res


async def post_game_rounds(
    request: Request,
    db: Session,
    raw_data: schemas.PostGameRounds,
):
    room_id: Union[int, float] = raw_data.room_id
    round_number: Union[int, float] = raw_data.round_number
    word: str = raw_data.word
    category: str = raw_data.category
    difficulty: str = raw_data.difficulty
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)

    record_to_be_added = {
        "word": word,
        "room_id": room_id,
        "category": category,
        "difficulty": difficulty,
        "ended_at_dt": ended_at_dt,
        "round_number": round_number,
        "started_at_dt": started_at_dt,
    }
    new_game_rounds = models.GameRounds(**record_to_be_added)
    db.add(new_game_rounds)
    db.commit()
    db.refresh(new_game_rounds)
    game_rounds_inserted_record = new_game_rounds.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_rounds_inserted_record": game_rounds_inserted_record},
    }
    return res


async def put_game_rounds_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGameRoundsId,
):
    id: str = raw_data.id
    room_id: Union[int, float] = raw_data.room_id
    round_number: Union[int, float] = raw_data.round_number
    word: str = raw_data.word
    category: str = raw_data.category
    difficulty: str = raw_data.difficulty
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)

    query = db.query(models.GameRounds)
    query = query.filter(and_(models.GameRounds.id == id))
    game_rounds_edited_record = query.first()

    if game_rounds_edited_record:
        for key, value in {
            "id": id,
            "word": word,
            "room_id": room_id,
            "category": category,
            "difficulty": difficulty,
            "ended_at_dt": ended_at_dt,
            "round_number": round_number,
            "started_at_dt": started_at_dt,
        }.items():
            setattr(game_rounds_edited_record, key, value)

        db.commit()

        db.refresh(game_rounds_edited_record)

        game_rounds_edited_record = (
            game_rounds_edited_record.to_dict()
            if hasattr(game_rounds_edited_record, "to_dict")
            else vars(game_rounds_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_rounds_edited_record": game_rounds_edited_record},
    }
    return res


async def get_avatars(
    request: Request,
    db: Session,
):

    query = db.query(models.Avatars)

    avatars_all = query.all()
    avatars_all = (
        [new_data.to_dict() for new_data in avatars_all] if avatars_all else avatars_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"avatars_all": avatars_all},
    }
    return res


async def delete_game_rounds_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameRounds)
    query = query.filter(and_(models.GameRounds.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        game_rounds_deleted = record_to_delete.to_dict()
    else:
        game_rounds_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_rounds_deleted": game_rounds_deleted},
    }
    return res


async def get_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.Categories)

    categories_all = query.all()
    categories_all = (
        [new_data.to_dict() for new_data in categories_all]
        if categories_all
        else categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_all": categories_all},
    }
    return res


async def get_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    categories_one = query.first()

    categories_one = (
        (
            categories_one.to_dict()
            if hasattr(categories_one, "to_dict")
            else vars(categories_one)
        )
        if categories_one
        else categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_one": categories_one},
    }
    return res


async def post_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostCategories,
):
    name: str = raw_data.name
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "description": description,
        "created_at_dt": created_at_dt,
    }
    new_categories = models.Categories(**record_to_be_added)
    db.add(new_categories)
    db.commit()
    db.refresh(new_categories)
    categories_inserted_record = new_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_inserted_record": categories_inserted_record},
    }
    return res


async def put_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))
    categories_edited_record = query.first()

    if categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "description": description,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(categories_edited_record, key, value)

        db.commit()

        db.refresh(categories_edited_record)

        categories_edited_record = (
            categories_edited_record.to_dict()
            if hasattr(categories_edited_record, "to_dict")
            else vars(categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_edited_record": categories_edited_record},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def put_players_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayersId,
):
    id: str = raw_data.id
    username: str = raw_data.username
    avatar_id: Union[int, float] = raw_data.avatar_id
    is_guest: Union[int, float] = raw_data.is_guest
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Players)
    query = query.filter(and_(models.Players.id == id))
    players_edited_record = query.first()

    if players_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_guest": is_guest,
            "username": username,
            "avatar_id": avatar_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(players_edited_record, key, value)

        db.commit()

        db.refresh(players_edited_record)

        players_edited_record = (
            players_edited_record.to_dict()
            if hasattr(players_edited_record, "to_dict")
            else vars(players_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"players_edited_record": players_edited_record},
    }
    return res


async def delete_players_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Players)
    query = query.filter(and_(models.Players.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        players_deleted = record_to_delete.to_dict()
    else:
        players_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"players_deleted": players_deleted},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_words(
    request: Request,
    db: Session,
):

    query = db.query(models.Words)

    words_all = query.all()
    words_all = (
        [new_data.to_dict() for new_data in words_all] if words_all else words_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"words_all": words_all},
    }
    return res


async def get_words_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Words)
    query = query.filter(and_(models.Words.id == id))

    words_one = query.first()

    words_one = (
        (words_one.to_dict() if hasattr(words_one, "to_dict") else vars(words_one))
        if words_one
        else words_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"words_one": words_one},
    }
    return res


async def post_words(
    request: Request,
    db: Session,
    raw_data: schemas.PostWords,
):
    word: str = raw_data.word
    category_id: Union[int, float] = raw_data.category_id
    difficulty: str = raw_data.difficulty
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "word": word,
        "difficulty": difficulty,
        "category_id": category_id,
        "created_at_dt": created_at_dt,
    }
    new_words = models.Words(**record_to_be_added)
    db.add(new_words)
    db.commit()
    db.refresh(new_words)
    words_inserted_record = new_words.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"words_inserted_record": words_inserted_record},
    }
    return res


async def put_words_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWordsId,
):
    id: str = raw_data.id
    word: str = raw_data.word
    category_id: Union[int, float] = raw_data.category_id
    difficulty: str = raw_data.difficulty
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Words)
    query = query.filter(and_(models.Words.id == id))
    words_edited_record = query.first()

    if words_edited_record:
        for key, value in {
            "id": id,
            "word": word,
            "difficulty": difficulty,
            "category_id": category_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(words_edited_record, key, value)

        db.commit()

        db.refresh(words_edited_record)

        words_edited_record = (
            words_edited_record.to_dict()
            if hasattr(words_edited_record, "to_dict")
            else vars(words_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"words_edited_record": words_edited_record},
    }
    return res


async def get_guess_events(
    request: Request,
    db: Session,
):

    query = db.query(models.GuessEvents)

    guess_events_all = query.all()
    guess_events_all = (
        [new_data.to_dict() for new_data in guess_events_all]
        if guess_events_all
        else guess_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"guess_events_all": guess_events_all},
    }
    return res


async def get_guess_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GuessEvents)
    query = query.filter(and_(models.GuessEvents.id == id))

    guess_events_one = query.first()

    guess_events_one = (
        (
            guess_events_one.to_dict()
            if hasattr(guess_events_one, "to_dict")
            else vars(guess_events_one)
        )
        if guess_events_one
        else guess_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"guess_events_one": guess_events_one},
    }
    return res


async def post_guess_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostGuessEvents,
):
    round_id: Union[int, float] = raw_data.round_id
    player_id: Union[int, float] = raw_data.player_id
    guess_text: str = raw_data.guess_text
    is_correct: Union[int, float] = raw_data.is_correct
    points_awarded: Union[int, float] = raw_data.points_awarded
    submitted_at_dt: str = convert_to_datetime(raw_data.submitted_at_dt)

    record_to_be_added = {
        "round_id": round_id,
        "player_id": player_id,
        "guess_text": guess_text,
        "is_correct": is_correct,
        "points_awarded": points_awarded,
        "submitted_at_dt": submitted_at_dt,
    }
    new_guess_events = models.GuessEvents(**record_to_be_added)
    db.add(new_guess_events)
    db.commit()
    db.refresh(new_guess_events)
    guess_events_inserted_record = new_guess_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"guess_events_inserted_record": guess_events_inserted_record},
    }
    return res


async def put_guess_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGuessEventsId,
):
    id: str = raw_data.id
    round_id: Union[int, float] = raw_data.round_id
    player_id: Union[int, float] = raw_data.player_id
    guess_text: str = raw_data.guess_text
    is_correct: Union[int, float] = raw_data.is_correct
    points_awarded: Union[int, float] = raw_data.points_awarded
    submitted_at_dt: str = convert_to_datetime(raw_data.submitted_at_dt)

    query = db.query(models.GuessEvents)
    query = query.filter(and_(models.GuessEvents.id == id))
    guess_events_edited_record = query.first()

    if guess_events_edited_record:
        for key, value in {
            "id": id,
            "round_id": round_id,
            "player_id": player_id,
            "guess_text": guess_text,
            "is_correct": is_correct,
            "points_awarded": points_awarded,
            "submitted_at_dt": submitted_at_dt,
        }.items():
            setattr(guess_events_edited_record, key, value)

        db.commit()

        db.refresh(guess_events_edited_record)

        guess_events_edited_record = (
            guess_events_edited_record.to_dict()
            if hasattr(guess_events_edited_record, "to_dict")
            else vars(guess_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"guess_events_edited_record": guess_events_edited_record},
    }
    return res


async def get_reactions(
    request: Request,
    db: Session,
):

    query = db.query(models.Reactions)

    reactions_all = query.all()
    reactions_all = (
        [new_data.to_dict() for new_data in reactions_all]
        if reactions_all
        else reactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_all": reactions_all},
    }
    return res


async def get_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reactions)
    query = query.filter(and_(models.Reactions.id == id))

    reactions_one = query.first()

    reactions_one = (
        (
            reactions_one.to_dict()
            if hasattr(reactions_one, "to_dict")
            else vars(reactions_one)
        )
        if reactions_one
        else reactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_one": reactions_one},
    }
    return res


async def post_reactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostReactions,
):
    message_id: Union[int, float] = raw_data.message_id
    player_id: Union[int, float] = raw_data.player_id
    reaction: str = raw_data.reaction
    reacted_at_dt: str = convert_to_datetime(raw_data.reacted_at_dt)

    record_to_be_added = {
        "reaction": reaction,
        "player_id": player_id,
        "message_id": message_id,
        "reacted_at_dt": reacted_at_dt,
    }
    new_reactions = models.Reactions(**record_to_be_added)
    db.add(new_reactions)
    db.commit()
    db.refresh(new_reactions)
    reactions_inserted_record = new_reactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_inserted_record": reactions_inserted_record},
    }
    return res


async def delete_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        categories_deleted = record_to_delete.to_dict()
    else:
        categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_deleted": categories_deleted},
    }
    return res


async def put_leaderboards_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeaderboardsId,
):
    id: str = raw_data.id
    room_id: Union[int, float] = raw_data.room_id
    player_id: Union[int, float] = raw_data.player_id
    total_points: Union[int, float] = raw_data.total_points
    rank: Union[int, float] = raw_data.rank
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Leaderboards)
    query = query.filter(and_(models.Leaderboards.id == id))
    leaderboards_edited_record = query.first()

    if leaderboards_edited_record:
        for key, value in {
            "id": id,
            "rank": rank,
            "room_id": room_id,
            "player_id": player_id,
            "total_points": total_points,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(leaderboards_edited_record, key, value)

        db.commit()

        db.refresh(leaderboards_edited_record)

        leaderboards_edited_record = (
            leaderboards_edited_record.to_dict()
            if hasattr(leaderboards_edited_record, "to_dict")
            else vars(leaderboards_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboards_edited_record": leaderboards_edited_record},
    }
    return res


async def delete_leaderboards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Leaderboards)
    query = query.filter(and_(models.Leaderboards.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leaderboards_deleted = record_to_delete.to_dict()
    else:
        leaderboards_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboards_deleted": leaderboards_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """pH4ltQR8je-WM7ERIzG8XWBUP6T0ek_YWL5slJCCA-A=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_chat_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.ChatMessages)

    chat_messages_all = query.all()
    chat_messages_all = (
        [new_data.to_dict() for new_data in chat_messages_all]
        if chat_messages_all
        else chat_messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_all": chat_messages_all},
    }
    return res


async def get_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    chat_messages_one = query.first()

    chat_messages_one = (
        (
            chat_messages_one.to_dict()
            if hasattr(chat_messages_one, "to_dict")
            else vars(chat_messages_one)
        )
        if chat_messages_one
        else chat_messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_one": chat_messages_one},
    }
    return res


async def post_chat_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostChatMessages,
):
    room_id: Union[int, float] = raw_data.room_id
    player_id: Union[int, float] = raw_data.player_id
    message_text: str = raw_data.message_text
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    record_to_be_added = {
        "room_id": room_id,
        "player_id": player_id,
        "sent_at_dt": sent_at_dt,
        "message_text": message_text,
    }
    new_chat_messages = models.ChatMessages(**record_to_be_added)
    db.add(new_chat_messages)
    db.commit()
    db.refresh(new_chat_messages)
    chat_messages_inserted_record = new_chat_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_inserted_record": chat_messages_inserted_record},
    }
    return res


async def put_chat_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChatMessagesId,
):
    id: str = raw_data.id
    room_id: Union[int, float] = raw_data.room_id
    player_id: Union[int, float] = raw_data.player_id
    message_text: str = raw_data.message_text
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))
    chat_messages_edited_record = query.first()

    if chat_messages_edited_record:
        for key, value in {
            "id": id,
            "room_id": room_id,
            "player_id": player_id,
            "sent_at_dt": sent_at_dt,
            "message_text": message_text,
        }.items():
            setattr(chat_messages_edited_record, key, value)

        db.commit()

        db.refresh(chat_messages_edited_record)

        chat_messages_edited_record = (
            chat_messages_edited_record.to_dict()
            if hasattr(chat_messages_edited_record, "to_dict")
            else vars(chat_messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_edited_record": chat_messages_edited_record},
    }
    return res


async def get_room_configs(
    request: Request,
    db: Session,
):

    query = db.query(models.RoomConfigs)

    room_configs_all = query.all()
    room_configs_all = (
        [new_data.to_dict() for new_data in room_configs_all]
        if room_configs_all
        else room_configs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"room_configs_all": room_configs_all},
    }
    return res


async def get_room_configs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RoomConfigs)
    query = query.filter(and_(models.RoomConfigs.id == id))

    room_configs_one = query.first()

    room_configs_one = (
        (
            room_configs_one.to_dict()
            if hasattr(room_configs_one, "to_dict")
            else vars(room_configs_one)
        )
        if room_configs_one
        else room_configs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"room_configs_one": room_configs_one},
    }
    return res


async def post_room_configs(
    request: Request,
    db: Session,
    raw_data: schemas.PostRoomConfigs,
):
    room_id: Union[int, float] = raw_data.room_id
    round_count: Union[int, float] = raw_data.round_count
    timer_duration_seconds: Union[int, float] = raw_data.timer_duration_seconds
    selected_categories: str = raw_data.selected_categories
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "room_id": room_id,
        "round_count": round_count,
        "created_at_dt": created_at_dt,
        "selected_categories": selected_categories,
        "timer_duration_seconds": timer_duration_seconds,
    }
    new_room_configs = models.RoomConfigs(**record_to_be_added)
    db.add(new_room_configs)
    db.commit()
    db.refresh(new_room_configs)
    room_configs_inserted_record = new_room_configs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"room_configs_inserted_record": room_configs_inserted_record},
    }
    return res


async def put_room_configs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRoomConfigsId,
):
    id: str = raw_data.id
    room_id: Union[int, float] = raw_data.room_id
    round_count: Union[int, float] = raw_data.round_count
    timer_duration_seconds: Union[int, float] = raw_data.timer_duration_seconds
    selected_categories: str = raw_data.selected_categories
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.RoomConfigs)
    query = query.filter(and_(models.RoomConfigs.id == id))
    room_configs_edited_record = query.first()

    if room_configs_edited_record:
        for key, value in {
            "id": id,
            "room_id": room_id,
            "round_count": round_count,
            "created_at_dt": created_at_dt,
            "selected_categories": selected_categories,
            "timer_duration_seconds": timer_duration_seconds,
        }.items():
            setattr(room_configs_edited_record, key, value)

        db.commit()

        db.refresh(room_configs_edited_record)

        room_configs_edited_record = (
            room_configs_edited_record.to_dict()
            if hasattr(room_configs_edited_record, "to_dict")
            else vars(room_configs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"room_configs_edited_record": room_configs_edited_record},
    }
    return res


async def get_app_users(
    request: Request,
    db: Session,
):

    query = db.query(models.AppUsers)

    app_users_all = query.all()
    app_users_all = (
        [new_data.to_dict() for new_data in app_users_all]
        if app_users_all
        else app_users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_users_all": app_users_all},
    }
    return res


async def get_app_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppUsers)
    query = query.filter(and_(models.AppUsers.id == id))

    app_users_one = query.first()

    app_users_one = (
        (
            app_users_one.to_dict()
            if hasattr(app_users_one, "to_dict")
            else vars(app_users_one)
        )
        if app_users_one
        else app_users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_users_one": app_users_one},
    }
    return res


async def post_app_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostAppUsers,
):
    email: str = raw_data.email
    username: str = raw_data.username
    password: str = raw_data.password
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "username": username,
        "is_verified": is_verified,
        "created_at_dt": created_at_dt,
    }
    new_app_users = models.AppUsers(**record_to_be_added)
    db.add(new_app_users)
    db.commit()
    db.refresh(new_app_users)
    app_users_inserted_record = new_app_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_users_inserted_record": app_users_inserted_record},
    }
    return res


async def put_app_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAppUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    username: str = raw_data.username
    password: str = raw_data.password
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AppUsers)
    query = query.filter(and_(models.AppUsers.id == id))
    app_users_edited_record = query.first()

    if app_users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "username": username,
            "is_verified": is_verified,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(app_users_edited_record, key, value)

        db.commit()

        db.refresh(app_users_edited_record)

        app_users_edited_record = (
            app_users_edited_record.to_dict()
            if hasattr(app_users_edited_record, "to_dict")
            else vars(app_users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_users_edited_record": app_users_edited_record},
    }
    return res


async def get_rooms(
    request: Request,
    db: Session,
):

    query = db.query(models.Rooms)

    rooms_all = query.all()
    rooms_all = (
        [new_data.to_dict() for new_data in rooms_all] if rooms_all else rooms_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rooms_all": rooms_all},
    }
    return res


async def get_rooms_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Rooms)
    query = query.filter(and_(models.Rooms.id == id))

    rooms_one = query.first()

    rooms_one = (
        (rooms_one.to_dict() if hasattr(rooms_one, "to_dict") else vars(rooms_one))
        if rooms_one
        else rooms_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rooms_one": rooms_one},
    }
    return res


async def post_rooms(
    request: Request,
    db: Session,
    raw_data: schemas.PostRooms,
):
    room_code: str = raw_data.room_code
    host_user_id: Union[int, float] = raw_data.host_user_id
    status: str = raw_data.status
    max_players: Union[int, float] = raw_data.max_players
    round_count: Union[int, float] = raw_data.round_count
    timer_duration_seconds: Union[int, float] = raw_data.timer_duration_seconds
    selected_categories: str = raw_data.selected_categories
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "room_code": room_code,
        "max_players": max_players,
        "round_count": round_count,
        "host_user_id": host_user_id,
        "created_at_dt": created_at_dt,
        "selected_categories": selected_categories,
        "timer_duration_seconds": timer_duration_seconds,
    }
    new_rooms = models.Rooms(**record_to_be_added)
    db.add(new_rooms)
    db.commit()
    db.refresh(new_rooms)
    rooms_inserted_record = new_rooms.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rooms_inserted_record": rooms_inserted_record},
    }
    return res


async def put_rooms_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRoomsId,
):
    id: str = raw_data.id
    room_code: str = raw_data.room_code
    host_user_id: Union[int, float] = raw_data.host_user_id
    status: str = raw_data.status
    max_players: Union[int, float] = raw_data.max_players
    round_count: Union[int, float] = raw_data.round_count
    timer_duration_seconds: Union[int, float] = raw_data.timer_duration_seconds
    selected_categories: str = raw_data.selected_categories
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Rooms)
    query = query.filter(and_(models.Rooms.id == id))
    rooms_edited_record = query.first()

    if rooms_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "room_code": room_code,
            "max_players": max_players,
            "round_count": round_count,
            "host_user_id": host_user_id,
            "created_at_dt": created_at_dt,
            "selected_categories": selected_categories,
            "timer_duration_seconds": timer_duration_seconds,
        }.items():
            setattr(rooms_edited_record, key, value)

        db.commit()

        db.refresh(rooms_edited_record)

        rooms_edited_record = (
            rooms_edited_record.to_dict()
            if hasattr(rooms_edited_record, "to_dict")
            else vars(rooms_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rooms_edited_record": rooms_edited_record},
    }
    return res


async def get_avatars_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Avatars)
    query = query.filter(and_(models.Avatars.id == id))

    avatars_one = query.first()

    avatars_one = (
        (
            avatars_one.to_dict()
            if hasattr(avatars_one, "to_dict")
            else vars(avatars_one)
        )
        if avatars_one
        else avatars_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"avatars_one": avatars_one},
    }
    return res


async def post_avatars(
    request: Request,
    db: Session,
    raw_data: schemas.PostAvatars,
):
    name: str = raw_data.name
    image_url: str = raw_data.image_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "image_url": image_url,
        "created_at_dt": created_at_dt,
    }
    new_avatars = models.Avatars(**record_to_be_added)
    db.add(new_avatars)
    db.commit()
    db.refresh(new_avatars)
    avatars_inserted_record = new_avatars.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"avatars_inserted_record": avatars_inserted_record},
    }
    return res


async def put_avatars_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAvatarsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    image_url: str = raw_data.image_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Avatars)
    query = query.filter(and_(models.Avatars.id == id))
    avatars_edited_record = query.first()

    if avatars_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "image_url": image_url,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(avatars_edited_record, key, value)

        db.commit()

        db.refresh(avatars_edited_record)

        avatars_edited_record = (
            avatars_edited_record.to_dict()
            if hasattr(avatars_edited_record, "to_dict")
            else vars(avatars_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"avatars_edited_record": avatars_edited_record},
    }
    return res


async def delete_avatars_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Avatars)
    query = query.filter(and_(models.Avatars.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        avatars_deleted = record_to_delete.to_dict()
    else:
        avatars_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"avatars_deleted": avatars_deleted},
    }
    return res


async def delete_guess_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GuessEvents)
    query = query.filter(and_(models.GuessEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        guess_events_deleted = record_to_delete.to_dict()
    else:
        guess_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"guess_events_deleted": guess_events_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhcHVydmEuc21yaXRpKzlAbWF5c29uLmRldiIsICJ1c2VyX2lkIjogIjIwZDFhNTlmMzMyMjRhMjE4OGJkNGYxNzkyOTA1MGU3IiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMTIiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIjIwZDFhNTlmMzMyMjRhMjE4OGJkNGYxNzkyOTA1MGU3IiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgxMTU2OTk0LCAiZXhwaXJ5X3RpbWUiOiAxNzgxMTU2OTk0fUCO6Yf5SgD-2rZcQ1r4viC06rBixApCCGS2hG_P6zlaK-YFDud9ntV1EDF4ITAHRlJLkVX1061rkAHQUsJYeg8",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_144f82648b4d4d768714344e9c073606",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def put_reactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReactionsId,
):
    id: str = raw_data.id
    message_id: Union[int, float] = raw_data.message_id
    player_id: Union[int, float] = raw_data.player_id
    reaction: str = raw_data.reaction
    reacted_at_dt: str = convert_to_datetime(raw_data.reacted_at_dt)

    query = db.query(models.Reactions)
    query = query.filter(and_(models.Reactions.id == id))
    reactions_edited_record = query.first()

    if reactions_edited_record:
        for key, value in {
            "id": id,
            "reaction": reaction,
            "player_id": player_id,
            "message_id": message_id,
            "reacted_at_dt": reacted_at_dt,
        }.items():
            setattr(reactions_edited_record, key, value)

        db.commit()

        db.refresh(reactions_edited_record)

        reactions_edited_record = (
            reactions_edited_record.to_dict()
            if hasattr(reactions_edited_record, "to_dict")
            else vars(reactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_edited_record": reactions_edited_record},
    }
    return res


async def delete_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reactions)
    query = query.filter(and_(models.Reactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reactions_deleted = record_to_delete.to_dict()
    else:
        reactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_deleted": reactions_deleted},
    }
    return res


async def delete_room_configs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RoomConfigs)
    query = query.filter(and_(models.RoomConfigs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        room_configs_deleted = record_to_delete.to_dict()
    else:
        room_configs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"room_configs_deleted": room_configs_deleted},
    }
    return res


async def delete_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chat_messages_deleted = record_to_delete.to_dict()
    else:
        chat_messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_deleted": chat_messages_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """pH4ltQR8je-WM7ERIzG8XWBUP6T0ek_YWL5slJCCA-A="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def delete_words_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Words)
    query = query.filter(and_(models.Words.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        words_deleted = record_to_delete.to_dict()
    else:
        words_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"words_deleted": words_deleted},
    }
    return res


async def delete_app_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppUsers)
    query = query.filter(and_(models.AppUsers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        app_users_deleted = record_to_delete.to_dict()
    else:
        app_users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_users_deleted": app_users_deleted},
    }
    return res


async def delete_rooms_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Rooms)
    query = query.filter(and_(models.Rooms.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        rooms_deleted = record_to_delete.to_dict()
    else:
        rooms_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rooms_deleted": rooms_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """pH4ltQR8je-WM7ERIzG8XWBUP6T0ek_YWL5slJCCA-A="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res
