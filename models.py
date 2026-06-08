from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AppUsers(Base):
    __tablename__ = "app_users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    username = Column(String, nullable=True)
    password = Column(String)
    is_verified = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Avatars(Base):
    __tablename__ = "avatars"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    image_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Categories(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    description = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ChatMessages(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    room_id = Column(Integer)
    player_id = Column(Integer)
    message_text = Column(String)
    sent_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GameRounds(Base):
    __tablename__ = "game_rounds"

    id = Column(Integer, primary_key=True, autoincrement=True)
    room_id = Column(Integer)
    round_number = Column(Integer)
    word = Column(String)
    category = Column(String, nullable=True)
    difficulty = Column(String, nullable=True)
    started_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    ended_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GuessEvents(Base):
    __tablename__ = "guess_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    round_id = Column(Integer)
    player_id = Column(Integer)
    guess_text = Column(String)
    is_correct = Column(Integer)
    points_awarded = Column(Integer)
    submitted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Leaderboards(Base):
    __tablename__ = "leaderboards"

    id = Column(Integer, primary_key=True, autoincrement=True)
    room_id = Column(Integer)
    player_id = Column(Integer)
    total_points = Column(Integer)
    rank = Column(Integer, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Players(Base):
    __tablename__ = "players"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String)
    avatar_id = Column(Integer, nullable=True)
    is_guest = Column(Integer)
    user_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Reactions(Base):
    __tablename__ = "reactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    message_id = Column(Integer)
    player_id = Column(Integer)
    reaction = Column(String)
    reacted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RoomConfigs(Base):
    __tablename__ = "room_configs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    room_id = Column(Integer)
    round_count = Column(Integer)
    timer_duration_seconds = Column(Integer)
    selected_categories = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Rooms(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, autoincrement=True)
    room_code = Column(String)
    host_user_id = Column(Integer)
    status = Column(String)
    max_players = Column(Integer, nullable=True)
    round_count = Column(Integer, nullable=True)
    timer_duration_seconds = Column(Integer, nullable=True)
    selected_categories = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Words(Base):
    __tablename__ = "words"

    id = Column(Integer, primary_key=True, autoincrement=True)
    word = Column(String)
    category_id = Column(Integer)
    difficulty = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


