from fastapi import APIRouter
from app.users.dao import UserDAO
from app.users.schemas import UsersAddSchema, UserResponseSchema, UserUpdateSchema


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

@router.get("/{user_id}/")
async def get_user_by_id(user_id: int) -> dict[str, UserResponseSchema | str]:
    user: UserResponseSchema | None = await UserDAO.find_by_id(user_id) # type: ignore
    if user:
        return {"user": user}
    else:
        return {"message": "User not found!"}

@router.put("/update/{user_id}/")
async def update_user(user_id: int, user: UserUpdateSchema) -> dict[str, str]:
    updated_count = await UserDAO.update(
        filter_by={"id": user_id},
        **user.model_dump()
    )

    if updated_count:
        return {"message": "User updated successfully!"}
    else:
        return {"message": "Error updating user!"}


@router.delete("/delete/{user_id}/")
async def delete_user(user_id: int) -> dict[str, str]:
    deleted_count = await UserDAO.delete(id=user_id)
    if deleted_count:
        return {"message": "User deleted successfully!"}
    else:
        return {"message": "Error deleting user!"}
