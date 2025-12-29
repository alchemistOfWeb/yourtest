from fastapi import FastAPI
from app.users.router import router as router_users
from app.quizes.router import router as router_quizes

app = FastAPI()


@app.get("/")
def home_page():
    return {"message": "hello world!"}


app.include_router(router_users)
app.include_router(router_quizes)