# app/services.py
from datetime import datetime, timezone
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy import select, and_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

import models
import schemas

############################################################################### ОБЪЯВЛЕНИЯ

async def add_advertisement(
        session: AsyncSession,
        orm_model: type[models.Advertisement],
        advertisement_data: schemas.CreateAdvertisementRequest
) -> models.Advertisement:
    """
    Универсальная функция для добавления записи в БД.
    """
    new_advertisement = orm_model(**advertisement_data.model_dump())
    session.add(new_advertisement)
    try:
        await session.commit()
        await session.refresh(new_advertisement)
        return new_advertisement
    except IntegrityError as e:
        await session.rollback()
        # Проверяем, является ли ошибка нарушением уникальности (код 23505 для PostgreSQL)
        if isinstance(e.orig, IntegrityError.UniqueViolationError) and e.orig.pgcode == '23505':
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Item with such data already exists."
            )
        else:
            # Если это другая ошибка целостности, пробрасываем её дальше
            raise e


async def get_advertisement(session, orm_model, advertisement_id):
    stmt = (
        select(orm_model)
        .options(joinedload(orm_model.author))  # ← загружаем автора
        .where(orm_model.id == advertisement_id)
    )
    result = await session.execute(stmt)
    advertisement = result.unique().scalar_one_or_none()
    if not advertisement:
        raise HTTPException(status_code=404, detail="Not found")
    return advertisement


async def search_advertisements(
        session: AsyncSession,
        orm_model: type[models.Advertisement],
        params: schemas.SearchAdvertisementParams  # ← принимаем схему!
) -> list[models.Advertisement]:
    """
    Поиск объявлений по фильтрам из схемы.
    """
    stmt = select(orm_model).options(joinedload(orm_model.author))
    conditions = []

    # Распаковываем параметры из схемы
    if params.title:
        conditions.append(orm_model.title.ilike(f"%{params.title}%"))

    if params.description:
        conditions.append(orm_model.description.ilike(f"%{params.description}%"))

    if params.price_min is not None:
        conditions.append(orm_model.price >= params.price_min)

    if params.price_max is not None:
        conditions.append(orm_model.price <= params.price_max)

    if params.user_id is not None:
        conditions.append(orm_model.user_id == params.user_id)

    if params.author_name:
        stmt = stmt.join(models.User).where(
            models.User.name.ilike(f"%{params.author_name}%")
        )

    if conditions:
        stmt = stmt.where(and_(*conditions))

    result = await session.execute(stmt)
    return result.scalars().all()


async def update_advertisement(
        session: AsyncSession,
        orm_model: type[models.Advertisement],
        advertisement_id: int,
        update_data: schemas.UpdateAdvertisementRequest
) -> models.Advertisement:
    """
    Обновляет запись. Если done=True, автоматически проставляет finish_time.
    """
    advertisement = await get_advertisement(session, orm_model, advertisement_id)

    # Преобразуем update_data в словарь, исключая поля со значением None
    update_dict = update_data.model_dump(exclude_unset=True)

    for key, value in update_dict.items():
        setattr(advertisement, key, value)

    # # Если дело отмечено как выполненное, и finish_time ещё нет, ставим текущее время
    # if update_dict.get('done') and item.finish_time is None:
    #     item.finish_time = datetime.now(timezone.utc)
    #
    # # Если дело снова стало невыполненным, сбрасываем finish_time
    # if update_dict.get('done') is False:
    #     item.finish_time = None

    await session.commit()
    await session.refresh(advertisement)
    return advertisement


async def delete_advertisement(
        session: AsyncSession,
        orm_model: type[models.Advertisement],
        advertisement_id: int
) -> None:
    """
    Удаляет запись.
    """
    advertisement = await get_advertisement(session, orm_model, advertisement_id)
    await session.delete(advertisement)
    await session.commit()

    ############################################################################### ПОЛЬЗОВАТЕЛИ

async def add_user(
        session: AsyncSession,
        orm_model: type[models.User],
        user_data: schemas.CreateUserRequest
) -> models.User:
    """
    Универсальная функция для добавления записи в БД.
    """
    new_user = orm_model(**user_data.model_dump())
    session.add(new_user)
    try:
        await session.commit()
        await session.refresh(new_user)
        return new_user
    except IntegrityError as e:
        await session.rollback()
        # Проверяем, является ли ошибка нарушением уникальности (код 23505 для PostgreSQL)
        if isinstance(e.orig, IntegrityError.UniqueViolationError) and e.orig.pgcode == '23505':
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Item with such data already exists."
            )
        else:
            # Если это другая ошибка целостности, пробрасываем её дальше
            raise e

async def get_user(
        session: AsyncSession,
        orm_model: type[models.User],
        user_id: int
) -> models.User:
    """
    Получает запись по ID или выбрасывает 404.
    """
    stmt = select(orm_model).where(orm_model.id == user_id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{orm_model.__name__} with id {user_id} not found"
        )
    return user

async def update_user(
        session: AsyncSession,
        orm_model: type[models.User],
        user_id: int,
        update_data: schemas.UpdateUserRequest
) -> models.User:
    """
    Обновляет запись. Если done=True, автоматически проставляет finish_time.
    """
    user = await get_user(session, orm_model, user_id)

    # Преобразуем update_data в словарь, исключая поля со значением None
    update_dict = update_data.model_dump(exclude_unset=True)

    for key, value in update_dict.items():
        setattr(user, key, value)

    # # Если дело отмечено как выполненное, и finish_time ещё нет, ставим текущее время
    # if update_dict.get('done') and item.finish_time is None:
    #     item.finish_time = datetime.now(timezone.utc)
    #
    # # Если дело снова стало невыполненным, сбрасываем finish_time
    # if update_dict.get('done') is False:
    #     item.finish_time = None

    await session.commit()
    await session.refresh(user)
    return user

async def delete_user(
        session: AsyncSession,
        orm_model: type[models.User],
        user_id: int
) -> None:
    """
    Удаляет запись.
    """
    user = await get_user(session, orm_model, user_id)
    await session.delete(user)
    await session.commit()
