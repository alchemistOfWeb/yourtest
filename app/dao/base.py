from typing import Type
from sqlalchemy import (
    select as sqlalchemy_select, 
    update as sqlalchemy_update, 
    delete as sqlalchemy_delete
)
from app.database import Base, async_session_maker
from sqlalchemy.exc import SQLAlchemyError


class BaseDAO:
    model: Type[Base] = None  # type: ignore

    @classmethod
    async def find_all(cls, **filter_by):
        async with async_session_maker() as session:
            query = sqlalchemy_select(cls.model).filter_by(**filter_by)
            result = await session.execute(query)
            return result.scalars().all()
        
    
        
    @classmethod
    async def find_by_id(cls, id_):
        async with async_session_maker() as session:
            query = sqlalchemy_select(cls.model).where(cls.model.id == id_)
            result = await session.execute(query)
            return result.scalars().first()
        
    @classmethod
    async def add(cls, **values):
        async with async_session_maker() as session:
            async with session.begin():
                new_instance = cls.model(**values)
                session.add(new_instance)
                try:
                    await session.commit()
                except SQLAlchemyError as e:
                    await session.rollback()
                    raise e
                return new_instance
            
    @classmethod
    async def update(cls, filter_by, **values):
        async with async_session_maker() as session:
            async with session.begin():
                query = (
                    sqlalchemy_update(cls.model)
                    .where(*[getattr(cls.model, k) == v for k, v in filter_by.items()])
                    .values(**values)
                    .execution_options(synchronize_session="fetch")
                )
                result = await session.execute(query)
                try:
                    await session.commit()
                except SQLAlchemyError as e:
                    await session.rollback()
                    raise e
                return result.rowcount
            
    @classmethod
    async def delete(cls, delete_all: bool = False, **filter_by):
        if not delete_all and not filter_by:
            raise ValueError("Необходимо указать хотя бы один параметр для удаления.")

        async with async_session_maker() as session:
            async with session.begin():
                query = sqlalchemy_delete(cls.model).filter_by(**filter_by)
                result = await session.execute(query)
                try:
                    await session.commit()
                except SQLAlchemyError as e:
                    await session.rollback()
                    raise e
                return result.rowcount