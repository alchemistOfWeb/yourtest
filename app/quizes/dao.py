from app.dao.base import BaseDAO
from app.quizes.models import Quiz, Question
from sqlalchemy import select
from typing import Optional
from app.database import async_session_maker


class QuizDAO(BaseDAO):
    model = Quiz

    @classmethod
    async def search(
        cls,
        owner_id: Optional[int] = None,
        title_contains: Optional[str] = None,
        desc_contains: Optional[str] = None,
        sort_by: str = "id",
        sort_dir: str = "asc",
        limit: int = 50,
        offset: int = 0,
    ) -> list[Quiz]:
        sort_map = {
            "id": Quiz.id,
            "title": Quiz.title,
            "owner_id": Quiz.owner_id,
            "created_at": Quiz.created_at,
        }
        sort_col = sort_map.get(sort_by, Quiz.id)
        order_expr = sort_col.asc() if sort_dir == "asc" else sort_col.desc()

        stmt = select(Quiz)

        if owner_id is not None:
            stmt = stmt.where(Quiz.owner_id == owner_id)
        if title_contains:
            stmt = stmt.where(Quiz.title.ilike(f"%{title_contains}%"))
        if desc_contains:
            stmt = stmt.where(Quiz.description.ilike(f"%{desc_contains}%"))

        stmt = stmt.order_by(order_expr).limit(limit).offset(offset)

        async with async_session_maker() as session:
            res = await session.execute(stmt)
            return res.scalars().all()

class QuestionDAO(BaseDAO):
    model = Question