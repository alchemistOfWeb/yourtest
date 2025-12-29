from fastapi import APIRouter, Query
from app.quizes.dao import QuizDAO, QuestionDAO, AttemptDAO
from fastapi import HTTPException
from app.quizes.schemas import (
    QuizAddSchema, QuizResponseSchema,
    QuestionResponseSchema, QuestionAddSchema, QuestionUpdateSchema
)
from app.quizes.models import Quiz
from app.users.schemas import UserResponseSchema

# from sqlalchemy import select, and_


router = APIRouter(prefix='/quizzes', tags=['Quizzes Management'])

@router.get("/")
async def get_quizzes(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
) -> dict[str, list[QuizResponseSchema]]:
    # Task 7 pagination
    quizzes: list[QuizResponseSchema] = await QuizDAO.find_all(
        limit=limit, offset=offset, order_by="id", order_dir="asc") # type: ignore
    
    return {"quizzes": quizzes}


@router.get("/search/")
async def search_quizzes(
    owner_id: int | None = None,
    title_contains: str | None = None,
    desc_contains: str | None = None,
    sort_by: str = Query("id", pattern="^(id|title|owner_id|created_at)$"),
    sort_dir: str = Query("asc", pattern="^(asc|desc)$"),
    limit: int = 50,
    offset: int = 0,
) -> dict[str, list[QuizResponseSchema]]:
    # Task 5: SELECT WHERE and SORT BY
    quizzes = await QuizDAO.search(
        owner_id=owner_id,
        title_contains=title_contains,
        desc_contains=desc_contains,
        sort_by=sort_by,
        sort_dir=sort_dir,
        limit=limit,
        offset=offset,
    )
    return {"quizzes": [QuizResponseSchema.model_validate(q) for q in quizzes]}



@router.get("/stats/by-owner/")
async def quizzes_count_by_owner():
    # Task 5: GROUP
    data = await QuizDAO.count_by_owner()
    return {"stats": data}


@router.get("/{quiz_id}/with-owner/")
async def get_quiz_with_owner(quiz_id: int):
    # Task 5: JOIN
    row = await QuizDAO.get_with_owner(quiz_id)
    if not row:
        raise HTTPException(status_code=404, detail="Quiz not found")

    quiz, owner = row
    return {
        "quiz": QuizResponseSchema.model_validate(quiz),
        "owner": UserResponseSchema.model_validate(owner),
    }

@router.post("/add/")
async def add_quiz(quiz: QuizAddSchema) -> dict:
    check = await QuizDAO.add(**quiz.model_dump())

    if check:
        return {"message": "Quiz added successfully!", "quiz": quiz}
    else:
        return {"message": "Error adding quiz!"}
    
@router.get("/{quiz_id}/")
async def get_quiz_by_id(quiz_id: int) -> dict[str, QuizResponseSchema | str]:
    quiz: QuizResponseSchema | None = await QuizDAO.find_by_id(quiz_id) # type: ignore
    if quiz:
        return {"quiz": quiz}
    else:
        return {"message": "Quiz not found!"}
    
@router.put("/update/{quiz_id}/")
async def update_quiz(quiz_id: int, quiz: QuizAddSchema) -> dict[str, str]:
    updated_count = await QuizDAO.update(
        filter_by={"id": quiz_id},
        **quiz.model_dump()
    )

    if updated_count:
        return {"message": "Quiz updated successfully!"}
    else:
        return {"message": "Error updating quiz!"}
    
@router.delete("/delete/{quiz_id}/")
async def delete_quiz(quiz_id: int) -> dict[str, str]:
    deleted_count = await QuizDAO.delete(id=quiz_id)
    if deleted_count:
        return {"message": "Quiz deleted successfully!"}
    else:
        return {"message": "Error deleting quiz!"}
    

############# QUESTIONS #############

@router.get("/{quiz_id}/questions/")
async def get_questions(quiz_id: int) -> dict[str, list[QuestionResponseSchema]]:
    questions = await QuestionDAO.find_all(filter_by={"quiz_id": quiz_id})
    return {"questions": [QuestionResponseSchema.model_validate(q) for q in questions]}


@router.get("/{quiz_id}/questions/{question_id}/")
async def get_question(quiz_id: int, question_id: int) -> dict[str, QuestionResponseSchema]:
    q = await QuestionDAO.find_by_id(question_id)
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    return {"question": QuestionResponseSchema.model_validate(q)}


@router.post("/{quiz_id}/questions/add/")
async def add_question(quiz_id: int, payload: QuestionAddSchema) -> dict:
    created = await QuestionDAO.add(**payload.model_dump(), quiz_id=quiz_id)
    return {"message": "Question added successfully!", "question": QuestionResponseSchema.model_validate(created)}


@router.put("/{quiz_id}/questions/{question_id}/")
async def update_question(quiz_id: int, question_id: int, payload: QuestionUpdateSchema) -> dict:
    update_data = {k: v for k, v in payload.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")

    updated = await QuestionDAO.update(question_id, **update_data)
    if not updated:
        raise HTTPException(status_code=404, detail="Question not found")

    return {"message": "Question updated successfully!", "question": QuestionResponseSchema.model_validate(updated)}


@router.delete("/{quiz_id}/questions/{question_id}/")
async def delete_question(quiz_id: int, question_id: int) -> dict:
    ok = await QuestionDAO.delete(id=question_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Question not found")
    return {"message": "Question deleted successfully!"}


###### TODO: attempts


@router.patch("/{quiz_id}/attempts/expire/")
async def expire_attempts(
    quiz_id: int,
    minutes: int = Query(30, ge=1, le=60 * 24 * 30),
):
    updated = await AttemptDAO.expire_old_for_quiz(quiz_id=quiz_id, minutes=minutes)
    return {"updated_attempts": updated}