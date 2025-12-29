from typing import Optional
import re
from pydantic import BaseModel, ConfigDict, Field, EmailStr, field_validator
from typing import Any


class QuizAddSchema(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    owner_id: int
    
class QuizResponseSchema(BaseModel):
    id: int
    owner_id: int
    title: str
    description: Optional[str]
    model_config = ConfigDict(from_attributes=True)
    


class QuestionAddSchema(BaseModel):
    quiz_id: int
    question_text: str
    config: dict[str, Any]


class QuestionUpdateSchema(BaseModel):
    question_text: Optional[str] = None
    config: Optional[dict[str, Any]] = None


class QuestionResponseSchema(BaseModel):
    id: int
    quiz_id: int
    question_text: str
    config: dict[str, Any]

    class Config:
        from_attributes = True
