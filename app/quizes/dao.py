from app.dao.base import BaseDAO
from app.quizes.models import Quiz

class QuizDAO(BaseDAO):
    model = Quiz