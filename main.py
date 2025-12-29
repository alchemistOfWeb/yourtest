from fastapi import FastAPI
from pydantic import BaseModel


app = FastAPI()

class Quize(BaseModel):
    title: str


class Question(BaseModel):
    question: str
    answers: list[str]
    question_type: str


