from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, text, Text
from app.database import Base, int_pk, str_null_true, str_unique, str_null_false
from typing import Annotated, TYPE_CHECKING

from app.quizes.models import UserQuizAttempt, Comment

if TYPE_CHECKING:
    from app.quizes.models import Quiz


class User(Base):
    id: Mapped[int_pk]
    username: Mapped[str_unique]
    email: Mapped[str_unique]
    full_name: Mapped[str_null_false]
    bio: Mapped[str_null_true]

    quizzes: Mapped[list["Quiz"]] = relationship("Quiz", back_populates="owner")
    quiz_attempts: Mapped[list["UserQuizAttempt"]] = relationship("UserQuizAttempt", back_populates="user")
    comments: Mapped[list["Comment"]] = relationship("Comment", back_populates="user")

