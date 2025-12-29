from app.dao.base import BaseDAO
from app.quizes.models import Quiz, Question

class QuizDAO(BaseDAO):
    model = Quiz

class QuestionDAO(BaseDAO):
    model = Question