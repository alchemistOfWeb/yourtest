from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, text, Text
from app.database import Base, int_pk, str_null_true, str_unique, str_null_false
from typing import Annotated, TYPE_CHECKING
# only for type checking to avoid circular imports:
if TYPE_CHECKING:
    from app.users.models import User


class Quiz(Base):
    __tablename__ = "quizzes" # type: ignore

    id: Mapped[int_pk]
    title: Mapped[str_unique]
    description: Mapped[str_null_false]
    owner_id: Mapped[Annotated[int, mapped_column(ForeignKey("users.id"))]]
    owner: Mapped["User"] = relationship("User", back_populates="quizzes")
    questions: Mapped[list["Question"]] = relationship("Question", back_populates="quiz")
    comments: Mapped[list["Comment"]] = relationship("Comment", back_populates="quiz")


class Question(Base):
    id: Mapped[int_pk]
    quiz_id: Mapped[Annotated[int, mapped_column(ForeignKey("quizzes.id"))]]
    quiz: Mapped["Quiz"] = relationship("Quiz", back_populates="questions")
    question_text: Mapped[str_null_false]


class Comment(Base):
    id: Mapped[int_pk]
    quiz_id: Mapped[Annotated[int, mapped_column(ForeignKey("quizzes.id"))]]
    quiz: Mapped["Quiz"] = relationship("Quiz", back_populates="comments")
    content: Mapped[str_null_false]
