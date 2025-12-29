import requests

BASE_URL = "http://localhost:8000"

# SELECT ... WHERE (multiple conditions) + sorting
r = requests.get(
    f"{BASE_URL}/quizzes/search/",
    params={
        "owner_id": 1,
        "title_contains": "Quiz",
        "desc_contains": "Description",
        "sort_by": "created_at",
        "sort_dir": "desc",
        "limit": 50,
        "offset": 0,
    },
)
r.raise_for_status()
print("SEARCH:", r.json())

# SORT ONLY (same endpoint, just sorting params)
r = requests.get(
    f"{BASE_URL}/quizzes/search/",
    params={
        "sort_by": "title",
        "sort_dir": "asc",
        "limit": 20,
        "offset": 0,
    },
)
r.raise_for_status()
print("SORT:", r.json())

# GROUP BY: count quizzes per owner
r = requests.get(f"{BASE_URL}/quizzes/stats/by-owner/")
r.raise_for_status()
print("GROUP BY:", r.json())

# JOIN: quiz with owner
quiz_id = 1
r = requests.get(f"{BASE_URL}/quizzes/{quiz_id}/with-owner/")
r.raise_for_status()
print("JOIN:", r.json())

# UPDATE with non-trivial condition: expire old attempts
quiz_id = 1
r = requests.patch(
    f"{BASE_URL}/quizzes/{quiz_id}/attempts/expire/",
    params={"minutes": 30},
)
r.raise_for_status()
print("UPDATE:", r.json())
