from fastapi import APIRouter
from app.users.dao import UserDAO
from app.users.schemas import UsersAddSchema, UserResponseSchema


router = APIRouter(prefix='/users', tags=['Users Management'])

@router.get("/")
async def get_users() -> dict[str, list[UserResponseSchema]]:
    users: list[UserResponseSchema] = await UserDAO.find_all() # type: ignore
    return {"users": users}

@router.post("/add/")
async def register_user(user: UsersAddSchema) -> dict:
    check = await UserDAO.add(**user.model_dump())
    if check:
        return {"message": "User added successfully!", "user": user}
    else:
        return {"message": "Error adding user!"}