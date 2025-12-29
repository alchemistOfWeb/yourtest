from fastapi import APIRouter
from app.quizes.dao import QuizDAO
from app.quizes.schemas import QuizAddSchema, QuizResponseSchema


router = APIRouter(prefix='/quizzes', tags=['Quizzes Management'])

@router.get("/")
async def get_quizzes() -> dict[str, list[QuizResponseSchema]]:
    quizzes: list[QuizResponseSchema] = await QuizDAO.find_all() # type: ignore
    return {"quizzes": quizzes}

@router.post("/add/")
async def add_quiz(quiz: QuizAddSchema) -> dict:
    check = await QuizDAO.add(**quiz.model_dump())

    if check:
        return {"message": "Quiz added successfully!", "quiz": quiz}
    else:
        return {"message": "Error adding quiz!"}