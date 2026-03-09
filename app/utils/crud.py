# -*- coding: utf-8 -*-
from typing import Optional, Any, Sequence
from sqlalchemy import select, update, delete, func
from sqlalchemy.ext.asyncio import AsyncSession

class Crud():
    """
    Класс crud операций

    Формат композиции

    * Реализовал очень давно, добавляю в каждый проект/пет-проект где работа с SQL и нужен как раз таки круд
    """
    model: type

    async def get_all(
        self, 
        session: AsyncSession, 
        skip: int = 0, 
        limit: int = 100
    ) -> Sequence[Any]:
        """Получить все записи с пагинацией"""
        stmt = select(self.model).offset(skip).limit(limit)
        result = await session.execute(stmt)
        return result.scalars().all()

    async def get_by_id(self, session: AsyncSession, id: int) -> Optional[Any]:
        """Получить запись по ID"""
        return await session.get(self.model, id)
    
    async def one_or_none(self, session: AsyncSession, id: int) -> Optional[Any]:
        """Получить одну запись по ID или None"""
        result = await session.execute(
            select(self.model).where(self.model.id == id)
        )
        return result.scalar_one_or_none()
    
    async def filter_by(self, session: AsyncSession, **kwargs):
        """Фильтрация по полям (возвращает первую найденную)"""
        result = await session.execute(select(self.model).filter_by(**kwargs))
        return result.scalars().one_or_none()
    
    async def filter_all(self, session: AsyncSession, **kwargs) -> Sequence[Any]:
        """Фильтрация по полям (возвращает все найденные)"""
        stmt = select(self.model)
        for key, value in kwargs.items():
            if hasattr(self.model, key):
                stmt = stmt.where(getattr(self.model, key) == value)
        
        result = await session.execute(stmt)
        return result.scalars().all()

    async def add(self, session: AsyncSession, **kwargs):
        """Добавить новую запись"""
        result = self.model(**kwargs)
        session.add(result)
        await session.flush()
        await session.refresh(result)
        return result
    
    async def update(self, session: AsyncSession, id: int, **kwargs):
        """Обновить запись по ID"""
        result = await self.one_or_none(session, id=id)
        if not result:
            return None
        for key, value in kwargs.items():
            setattr(result, key, value)
        await session.flush()
        return result
    
    async def delete(self, session: AsyncSession, id: int):
        """Удалить запись по ID"""
        result = await self.one_or_none(session, id=id)
        if not result:
            return None
        await session.delete(result)
        await session.flush()
        return result
    
    async def exists(self, session: AsyncSession, id: int) -> bool:
        """Проверка существования записи"""
        stmt = select(self.model.id).where(self.model.id == id)
        result = await session.execute(stmt)
        return result.first() is not None