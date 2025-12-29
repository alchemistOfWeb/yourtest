from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy import ForeignKey, text, Text
from app.database import Base, int_pk, str_null_true, str_unique, str_null_false, created_at, updated_at
from typing import Annotated, TYPE_CHECKING, Any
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
    user_quiz_attempts: Mapped[list["UserQuizAttempt"]] = relationship("UserQuizAttempt", back_populates="quiz")


    time_limit_sec: Mapped[int | None] = mapped_column(nullable=True)
    shuffle_questions: Mapped[bool] = mapped_column(nullable=False, server_default=text("false"))
    shuffle_options: Mapped[bool] = mapped_column(nullable=False, server_default=text("false"))

    created_at: Mapped[created_at]
    updated_at: Mapped[updated_at]


class Question(Base):
    id: Mapped[int_pk]
    quiz_id: Mapped[Annotated[int, mapped_column(ForeignKey("quizzes.id"))]]
    quiz: Mapped["Quiz"] = relationship("Quiz", back_populates="questions")
    question_text: Mapped[str_null_false]

    config: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb"),
    )


"""

type: "single_choice" | "multiple_choice" | "text" | "number" ...
options: list[dict[str, Any]]
validation: regex, min_len, max_len, min, max ...
answer: correct_option_id | correct_option_ids | correct_text | correct_number ...
ui: shuffle_options, min_selected, max_selected, placeholder, step ...

Examples of config:

{
  "type": "single_choice",
  "options": [
    {"id": "a", "text": "Paris"},
    {"id": "b", "text": "London"},
    {"id": "c", "text": "Berlin"}
  ],
  "answer": {"correct_option_id": "a"},
  "ui": {"shuffle_options": true}
}

{
  "type": "multiple_choice",
  "options": [
    {"id": "a", "text": "2"},
    {"id": "b", "text": "3"},
    {"id": "c", "text": "4"}
  ],
  "answer": {"correct_option_ids": ["a", "b"]},
  "ui": {"min_selected": 1, "max_selected": 2}
}


{
  "type": "text",
  "validation": {"regex": "^[A-Za-z]{3,20}$", "min_len": 3, "max_len": 20},
  "ui": {"placeholder": "Enter a word"}
}


{
  "type": "number",
  "validation": {"min": 0, "max": 100},
  "ui": {"step": 1}
}

"""


class UserQuizAttempt(Base):
    __tablename__ = "user_quiz_attempts"  # type: ignore

    id: Mapped[int_pk]
    user_id: Mapped[Annotated[int, mapped_column(ForeignKey("users.id"), index=True)]]
    user: Mapped["User"] = relationship("User", back_populates="quiz_attempts")
    quiz_id: Mapped[Annotated[int, mapped_column(ForeignKey("quizzes.id"), index=True)]]
    quiz: Mapped["Quiz"] = relationship("Quiz", back_populates="user_quiz_attempts")

    answers: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb"),
    )
    # Example:
    # {
    #   "answers": [
    #     {"question_id": 10, "type": "single_choice", "value": "opt_2"},
    #     {"question_id": 11, "type": "multiple_choice", "value": ["opt_1","opt_3"]},
    #     {"question_id": 12, "type": "text", "value": "my answer"},
    #     {"question_id": 13, "type": "number", "value": 42}
    #   ]
    # }

    status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        server_default=text("'in_progress'"),
    )

    created_at: Mapped[created_at]
    updated_at: Mapped[updated_at]


class Comment(Base):
    id: Mapped[int_pk]
    quiz_id: Mapped[Annotated[int, mapped_column(ForeignKey("quizzes.id"))]]
    quiz: Mapped["Quiz"] = relationship("Quiz", back_populates="comments")
    user_id: Mapped[Annotated[int, mapped_column(ForeignKey("users.id"))]]
    user: Mapped["User"] = relationship("User", back_populates="comments")
    
    content: Mapped[str_null_false]

    created_at: Mapped[created_at]
    updated_at: Mapped[updated_at]
