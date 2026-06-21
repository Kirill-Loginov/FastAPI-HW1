# app/app.py
from typing import Annotated

from fastapi import FastAPI, Depends
from sqlalchemy.ext.asyncio import AsyncSession

import models
import schemas
from dependencies import get_db_session
from lifespan import lifespan
from services import (add_advertisement as add_adv, get_advertisement as get_adv,
                      update_advertisement as update_adv, delete_advertisement as delete_adv,
                      add_user as add_usr, get_user as get_usr, update_user as update_usr,
                      delete_user as delete_usr, search_advertisements as search_adv)

app = FastAPI(
    title="Advertisement board",
    description="This is a very simple Advertisement board API",
    version="0.0.1",
    lifespan=lifespan,
)

# Создаем тип для зависимости сессии
SessionDep = Annotated[AsyncSession, Depends(get_db_session)]

################################################################################# ОБЪЯВЛЕНИЯ

@app.post("/advertisement", response_model=schemas.CreateAdvertisementResponse, summary="Создать новое объявление")
async def create_advertisement(
        advertisement_data: schemas.CreateAdvertisementRequest,
        session: SessionDep
):
    new_advertisement = await add_adv(session, models.Advertisement, advertisement_data)
    return schemas.CreateAdvertisementResponse(id=new_advertisement.id)


@app.get("/advertisement/{advertisement_id}", response_model=schemas.GetAdvertisementResponse, summary="Получить объявление по ID")
async def get_advertisement(
        advertisement_id: int,
        session: SessionDep
):
    advertisement = await get_adv(session, models.Advertisement, advertisement_id)
    # Преобразуем ORM-модель в словарь и затем в Pydantic-схему
    return schemas.GetAdvertisementResponse(**advertisement.to_dict())


@app.patch("/advertisement/{advertisement_id}", response_model=schemas.UpdateAdvertisementResponse, summary="Обновить объявление")
async def update_advertisement(
        advertisement_id: int,
        update_data: schemas.UpdateAdvertisementRequest,
        session: SessionDep
):
    updated_advertisement = await update_adv(session, models.Advertisement, advertisement_id, update_data)
    return schemas.UpdateAdvertisementResponse(**updated_advertisement.to_dict())


@app.delete("/advertisement/{advertisement_id}", response_model=schemas.OKResponse, summary="Удалить объявление")
async def delete_advertisement(
        advertisement_id: int,
        session: SessionDep
):
    await delete_adv(session, models.Advertisement, advertisement_id)
    return schemas.OKResponse()

###################################################################################### ПОЛЬЗОВАТЕЛИ

@app.post("/user", response_model=schemas.CreateUserResponse, summary="Создать нового пользователя")
async def create_user(
        user_data: schemas.CreateUserRequest,
        session: SessionDep
):
    new_user = await add_usr(session, models.User, user_data)
    return schemas.CreateUserResponse(id=new_user.id)


@app.get("/user/{user_id}", response_model=schemas.GetUserResponse, summary="Получить пользователя по ID")
async def get_user(
        user_id: int,
        session: SessionDep
):
    user = await get_usr(session, models.User, user_id)
    # Преобразуем ORM-модель в словарь и затем в Pydantic-схему
    return schemas.GetUserResponse(**user.to_dict())


@app.patch("/user/{user_id}", response_model=schemas.UpdateUserResponse, summary="Обновить данные о пользователе")
async def update_user(
        user_id: int,
        update_data: schemas.UpdateUserRequest,
        session: SessionDep
):
    updated_user = await update_usr(session, models.User, user_id, update_data)
    return schemas.UpdateUserResponse(**updated_user.to_dict())


@app.delete("/user/{user_id}", response_model=schemas.OKResponse, summary="Удалить пользователя")
async def delete_user(
        user_id: int,
        session: SessionDep
):
    await delete_usr(session, models.User, user_id)
    return schemas.OKResponse()


@app.get("/advertisement", response_model=schemas.SearchAdvertisementResponse, summary="Поиск объявлений с параметрами")
async def search_advertisements(
        session: SessionDep,
        params: schemas.SearchAdvertisementParams = Depends()
):
    """
    Поиск объявлений с фильтрацией. Все параметры необязательные.

    Примеры:
    - `/advertisement` — все объявления
    - `/advertisement?title=гараж` — поиск по названию
    - `/advertisement?price_min=1000&price_max=50000` — поиск по цене
    - `/advertisement?author_name=Иван` — поиск по автору
    """
    advertisements = await search_adv(session, models.Advertisement, params)
    results = [schemas.GetAdvertisementResponse(**ad.to_dict()) for ad in advertisements]
    return schemas.SearchAdvertisementResponse(results=results, count=len(results))