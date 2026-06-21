# app/schemas.py
from pydantic import BaseModel
from typing import Optional

##################################################### ОБЪЯВЛЕНИЯ

class CreateAdvertisementRequest(BaseModel):
    title: str
    description: str
    price: float
    user_id: int


class CreateAdvertisementResponse(BaseModel):
    id: int


class GetAdvertisementResponse(BaseModel):
    id: int
    title: str
    description: str
    price: float
    user_id: int
    time_of_create: Optional[str] = None


class SearchAdvertisementParams(BaseModel):
    """Query-параметры для поиска объявлений"""
    title: Optional[str] = None
    description: Optional[str] = None
    price_min: Optional[float] = None
    price_max: Optional[float] = None
    author_name: Optional[str] = None
    user_id: Optional[int] = None


class SearchAdvertisementResponse(BaseModel):
    """Ответ со списком объявлений"""
    results: list[GetAdvertisementResponse]
    count: int


class UpdateAdvertisementRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None


class UpdateAdvertisementResponse(BaseModel):
    id: int
    title: str
    description: str
    price: float
    user_id: int
    time_of_create: Optional[str] = None

##################################################### ПОЛЬЗОВАТЕЛИ

class CreateUserRequest(BaseModel):
    name: str
    password: str


class CreateUserResponse(BaseModel):
    id: int


class GetUserResponse(BaseModel):
    id: int
    name: str
    registration_time: Optional[str] = None


class UpdateUserRequest(BaseModel):
    name: Optional[str] = None
    password: Optional[str] = None

class UpdateUserResponse(BaseModel):
    id: int
    name: str
    registration_time: Optional[str] = None

##################################################### ОТВЕТ

class OKResponse(BaseModel):
    status: str = "ok"