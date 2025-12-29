from app.dao.base import BaseDAO
from app.quizes.models import Quiz, Question, UserQuizAttempt
from datetime import datetime, timedelta
from app.users.models import User
from sqlalchemy import select, update
from typing import Optional
from app.database import async_session_maker

from sqlalchemy import func
from typing import Any


class QuizDAO(BaseDAO):
    model = Quiz


    @classmethod
    async def get_with_owner(cls, quiz_id: int):
        stmt = (
            select(Quiz, User)
            .join(User, User.id == Quiz.owner_id)
            .where(Quiz.id == quiz_id)
        )
        async with async_session_maker() as session:
            res = await session.execute(stmt)
            row = res.first()
            return row 

    @classmethod
    async def count_by_owner(cls) -> list[dict[str, Any]]:
        stmt = (
            select(
                Quiz.owner_id.label("owner_id"),
                func.count(Quiz.id).label("quizzes_count"),
            )
            .group_by(Quiz.owner_id)
            .order_by(func.count(Quiz.id).desc())
        )
        async with async_session_maker() as session:
            res = await session.execute(stmt)
            rows = res.all()
            return [{"owner_id": r.owner_id, "quizzes_count": r.quizzes_count} for r in rows]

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


class AttemptDAO(BaseDAO):
    model = UserQuizAttempt

    @classmethod
    async def expire_old_for_quiz(cls, quiz_id: int, minutes: int) -> int:
        cutoff = datetime.now() - timedelta(minutes=minutes)

        stmt = (
            update(UserQuizAttempt)
            .where(
                UserQuizAttempt.quiz_id == quiz_id,
                UserQuizAttempt.status == "in_progress",
                UserQuizAttempt.updated_at < cutoff,
            )
            .values(status="expired")
            .returning(UserQuizAttempt.id)
        )

        async with async_session_maker() as session:
            res = await session.execute(stmt)
            updated_ids = res.scalars().all()
            await session.commit()
            return len(updated_ids)