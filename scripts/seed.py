import random
import string
import requests

print("Starting data insertion via REST API...")

BASE_URL = "http://localhost:8002"

USERS_COUNT = 1_000
QUIZZES_COUNT = 10_000
QUESTIONS_MIN = 5
QUESTIONS_MAX = 10

session = requests.Session()


def rand_str(n: int) -> str:
    # Generates a random alphanumeric string.
    alphabet = string.ascii_lowercase + string.digits
    return "".join(random.choices(alphabet, k=n))


def make_user(i: int) -> dict:
    # Creates a simple unique user payload.
    uname = f"user_{i}_{rand_str(8)}"
    return {
        "email": f"{uname}@example.com",
        "username": uname,
        "full_name": f"Full Name {rand_str(12)}",
    }


def make_quiz(i: int, owner_id: int) -> dict:
    # Creates a quiz payload linked to an existing user.
    return {
        "title": f"Quiz_{i}_{rand_str(6)}",
        "description": f"Description_{rand_str(20)}",
        "owner_id": owner_id,
    }


def make_question(i: int) -> dict:
    # Creates a question payload with JSON config (variant A).
    qtype = random.choice(["single_choice", "multiple_choice", "text", "number"])

    if qtype == "single_choice":
        options = [{"id": f"opt_{k}", "text": f"Option_{k}_{rand_str(6)}"} for k in range(4)]
        config = {
            "type": "single_choice",
            "options": options,
            "answer": {"correct_option_id": random.choice(options)["id"]},
            "ui": {"shuffle_options": True},
        }

    elif qtype == "multiple_choice":
        options = [{"id": f"opt_{k}", "text": f"Option_{k}_{rand_str(6)}"} for k in range(5)]
        correct = random.sample([o["id"] for o in options], k=random.randint(1, 3))
        config = {
            "type": "multiple_choice",
            "options": options,
            "answer": {"correct_option_ids": correct},
            "ui": {"min_selected": 1, "max_selected": 3},
        }

    elif qtype == "text":
        config = {
            "type": "text",
            "validation": {"min_len": 3, "max_len": 40},
            "ui": {"placeholder": "Type your answer"},
        }

    else:  # number
        config = {
            "type": "number",
            "validation": {"min": 0, "max": 100},
            "ui": {"step": 1},
        }

    return {
        "question_text": f"Question_{i}_{rand_str(18)}?",
        "config": config,
    }


########## CREATE USERS ##########
user_ids: list[int] = []
for i in range(USERS_COUNT):
    payload = make_user(i)
    r = session.post(f"{BASE_URL}/users/add/", json=payload, timeout=30)
    r.raise_for_status()

    data = r.json()
    print(data)
    user_ids.append(data["user"]["id"])

    if (i + 1) % 100 == 0:
        print(f"Inserted users: {i + 1} / {USERS_COUNT}")

print("Users inserted. Creating quizzes and questions...")

########## CREATE QUIZZES + QUESTIONS ##########
question_counter = 0


for i in range(QUIZZES_COUNT):
    owner_id = random.choice(user_ids)
    quiz_payload = make_quiz(i, owner_id)

    rq = session.post(f"{BASE_URL}/quizzes/add/", json=quiz_payload, timeout=30)
    rq.raise_for_status()

    qdata = rq.json()
    print(qdata)
    quiz_id = qdata["quiz"]["id"]

    num_questions = random.randint(QUESTIONS_MIN, QUESTIONS_MAX)
    for _ in range(num_questions):
        question_payload = make_question(question_counter)

        # Adds questions under a quiz route.
        rqq = session.post(f"{BASE_URL}/quizzes/{quiz_id}/questions/add/", json=question_payload, timeout=30)
        rqq.raise_for_status()
        print(rqq.json())

        question_counter += 1

    if (i + 1) % 200 == 0:
        print(f"Inserted quizzes: {i + 1} / {QUIZZES_COUNT}, questions: {question_counter}")

print(f"Done. Users={len(user_ids)}, Quizzes={QUIZZES_COUNT}, Questions={question_counter}")
