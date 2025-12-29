from typing import Optional
import re
from pydantic import BaseModel, Field, EmailStr, field_validator

class QuizAddSchema(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    owner_id: int
    
class QuizResponseSchema(BaseModel):
    id: int
    owner_id: int
    title: str
    description: Optional[str]
    