
import json
import os

FILE_NAME = "saved_queries.json"


def load_saved_queries():

    if not os.path.exists(FILE_NAME):
        return []

    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        return []


def save_query(query):

    query = query.strip()

    if not query:
        return False

    saved_queries = load_saved_queries()

    if query.lower() in [q.lower() for q in saved_queries]:
        return False

    saved_queries.append(query)

    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(saved_queries, file, indent=4)

    return True


def delete_query(query):

    saved_queries = load_saved_queries()

    saved_queries = [
        q for q in saved_queries if q != query
    ]

    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(saved_queries, file, indent=4)
