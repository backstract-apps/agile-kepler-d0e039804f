from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AppUsers(BaseModel):
    email: str
    username: Optional[str]=None
    password: str
    is_verified: int
    created_at_dt: Optional[Any]=None


class ReadAppUsers(BaseModel):
    email: str
    username: Optional[str]=None
    password: str
    is_verified: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Avatars(BaseModel):
    name: str
    image_url: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadAvatars(BaseModel):
    name: str
    image_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Categories(BaseModel):
    name: str
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCategories(BaseModel):
    name: str
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ChatMessages(BaseModel):
    room_id: int
    player_id: int
    message_text: str
    sent_at_dt: Optional[Any]=None


class ReadChatMessages(BaseModel):
    room_id: int
    player_id: int
    message_text: str
    sent_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GameRounds(BaseModel):
    room_id: int
    round_number: int
    word: str
    category: Optional[str]=None
    difficulty: Optional[str]=None
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None


class ReadGameRounds(BaseModel):
    room_id: int
    round_number: int
    word: str
    category: Optional[str]=None
    difficulty: Optional[str]=None
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GuessEvents(BaseModel):
    round_id: int
    player_id: int
    guess_text: str
    is_correct: int
    points_awarded: int
    submitted_at_dt: Optional[Any]=None


class ReadGuessEvents(BaseModel):
    round_id: int
    player_id: int
    guess_text: str
    is_correct: int
    points_awarded: int
    submitted_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Leaderboards(BaseModel):
    room_id: int
    player_id: int
    total_points: int
    rank: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None


class ReadLeaderboards(BaseModel):
    room_id: int
    player_id: int
    total_points: int
    rank: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Players(BaseModel):
    username: str
    avatar_id: Optional[Union[int, float]]=None
    is_guest: int
    user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadPlayers(BaseModel):
    username: str
    avatar_id: Optional[Union[int, float]]=None
    is_guest: int
    user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reactions(BaseModel):
    message_id: int
    player_id: int
    reaction: str
    reacted_at_dt: Optional[Any]=None


class ReadReactions(BaseModel):
    message_id: int
    player_id: int
    reaction: str
    reacted_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RoomConfigs(BaseModel):
    room_id: int
    round_count: int
    timer_duration_seconds: int
    selected_categories: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadRoomConfigs(BaseModel):
    room_id: int
    round_count: int
    timer_duration_seconds: int
    selected_categories: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Rooms(BaseModel):
    room_code: str
    host_user_id: int
    status: str
    max_players: Optional[Union[int, float]]=None
    round_count: Optional[Union[int, float]]=None
    timer_duration_seconds: Optional[Union[int, float]]=None
    selected_categories: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadRooms(BaseModel):
    room_code: str
    host_user_id: int
    status: str
    max_players: Optional[Union[int, float]]=None
    round_count: Optional[Union[int, float]]=None
    timer_duration_seconds: Optional[Union[int, float]]=None
    selected_categories: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Words(BaseModel):
    word: str
    category_id: int
    difficulty: str
    created_at_dt: Optional[Any]=None


class ReadWords(BaseModel):
    word: str
    category_id: int
    difficulty: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostLeaderboards(BaseModel):
    room_id: Union[int, float] = Field(...)
    player_id: Union[int, float] = Field(...)
    total_points: Union[int, float] = Field(...)
    rank: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayers(BaseModel):
    username: str = Field(..., max_length=50)
    avatar_id: Optional[Union[int, float]]=None
    is_guest: Union[int, float] = Field(...)
    user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGameRounds(BaseModel):
    room_id: Union[int, float] = Field(...)
    round_number: Union[int, float] = Field(...)
    word: str = Field(..., max_length=100)
    category: Optional[str]=None
    difficulty: Optional[str]=None
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGameRoundsId(BaseModel):
    id: str = Field(..., max_length=100)
    room_id: Union[int, float] = Field(...)
    round_number: Union[int, float] = Field(...)
    word: str = Field(..., max_length=100)
    category: Optional[str]=None
    difficulty: Optional[str]=None
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCategories(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayersId(BaseModel):
    id: str = Field(..., max_length=100)
    username: str = Field(..., max_length=50)
    avatar_id: Optional[Union[int, float]]=None
    is_guest: Union[int, float] = Field(...)
    user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostWords(BaseModel):
    word: str = Field(..., max_length=100)
    category_id: Union[int, float] = Field(...)
    difficulty: str = Field(..., max_length=10)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWordsId(BaseModel):
    id: str = Field(..., max_length=100)
    word: str = Field(..., max_length=100)
    category_id: Union[int, float] = Field(...)
    difficulty: str = Field(..., max_length=10)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGuessEvents(BaseModel):
    round_id: Union[int, float] = Field(...)
    player_id: Union[int, float] = Field(...)
    guess_text: str = Field(..., max_length=100)
    is_correct: Union[int, float] = Field(...)
    points_awarded: Union[int, float] = Field(...)
    submitted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGuessEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    round_id: Union[int, float] = Field(...)
    player_id: Union[int, float] = Field(...)
    guess_text: str = Field(..., max_length=100)
    is_correct: Union[int, float] = Field(...)
    points_awarded: Union[int, float] = Field(...)
    submitted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReactions(BaseModel):
    message_id: Union[int, float] = Field(...)
    player_id: Union[int, float] = Field(...)
    reaction: str = Field(..., max_length=10)
    reacted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeaderboardsId(BaseModel):
    id: str = Field(..., max_length=100)
    room_id: Union[int, float] = Field(...)
    player_id: Union[int, float] = Field(...)
    total_points: Union[int, float] = Field(...)
    rank: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChatMessages(BaseModel):
    room_id: Union[int, float] = Field(...)
    player_id: Union[int, float] = Field(...)
    message_text: str = Field(..., max_length=100)
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChatMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    room_id: Union[int, float] = Field(...)
    player_id: Union[int, float] = Field(...)
    message_text: str = Field(..., max_length=100)
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRoomConfigs(BaseModel):
    room_id: Union[int, float] = Field(...)
    round_count: Union[int, float] = Field(...)
    timer_duration_seconds: Union[int, float] = Field(...)
    selected_categories: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRoomConfigsId(BaseModel):
    id: str = Field(..., max_length=100)
    room_id: Union[int, float] = Field(...)
    round_count: Union[int, float] = Field(...)
    timer_duration_seconds: Union[int, float] = Field(...)
    selected_categories: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAppUsers(BaseModel):
    email: str = Field(..., max_length=255)
    username: Optional[str]=None
    password: str = Field(..., max_length=255)
    is_verified: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAppUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    username: Optional[str]=None
    password: str = Field(..., max_length=255)
    is_verified: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRooms(BaseModel):
    room_code: str = Field(..., max_length=6)
    host_user_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    max_players: Optional[Union[int, float]]=None
    round_count: Optional[Union[int, float]]=None
    timer_duration_seconds: Optional[Union[int, float]]=None
    selected_categories: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRoomsId(BaseModel):
    id: str = Field(..., max_length=100)
    room_code: str = Field(..., max_length=6)
    host_user_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    max_players: Optional[Union[int, float]]=None
    round_count: Optional[Union[int, float]]=None
    timer_duration_seconds: Optional[Union[int, float]]=None
    selected_categories: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAvatars(BaseModel):
    name: str = Field(..., max_length=50)
    image_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAvatarsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=50)
    image_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    message_id: Union[int, float] = Field(...)
    player_id: Union[int, float] = Field(...)
    reaction: str = Field(..., max_length=10)
    reacted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetLeaderboardsIdQueryParams(BaseModel):
    """Query parameter validation for get_leaderboards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayersIdQueryParams(BaseModel):
    """Query parameter validation for get_players_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGameRoundsIdQueryParams(BaseModel):
    """Query parameter validation for get_game_rounds_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGameRoundsIdQueryParams(BaseModel):
    """Query parameter validation for delete_game_rounds_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayersIdQueryParams(BaseModel):
    """Query parameter validation for delete_players_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWordsIdQueryParams(BaseModel):
    """Query parameter validation for get_words_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGuessEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_guess_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeaderboardsIdQueryParams(BaseModel):
    """Query parameter validation for delete_leaderboards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRoomConfigsIdQueryParams(BaseModel):
    """Query parameter validation for get_room_configs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAppUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_app_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRoomsIdQueryParams(BaseModel):
    """Query parameter validation for get_rooms_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAvatarsIdQueryParams(BaseModel):
    """Query parameter validation for get_avatars_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAvatarsIdQueryParams(BaseModel):
    """Query parameter validation for delete_avatars_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGuessEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_guess_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRoomConfigsIdQueryParams(BaseModel):
    """Query parameter validation for delete_room_configs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_words_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAppUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_app_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRoomsIdQueryParams(BaseModel):
    """Query parameter validation for delete_rooms_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
