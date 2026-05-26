import json
import re

from flask import Flask, jsonify, render_template, request

from agent import build_user_context
from coach import generate_coach_response
from db import save_workout


app = Flask(__name__)

USER_ID = 5


def remember_exercises(response, seen_exercises):
    for exercise in response.get("exercises", []):
        name = exercise.get("name")
        if name and name not in seen_exercises:
            seen_exercises.append(name)


def find_exercises_user_already_did(user_input, seen_exercises):
    text = user_input.lower()
    if not re.search(r"\b(already did|done|completed|finished)\b", text):
        return []

    return [exercise for exercise in seen_exercises if exercise.lower() in text]


def is_replacement_request(user_input):
    return bool(re.search(r"\b(already did|another|replace|different|swap)\b", user_input.lower()))


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/coach")
def coach_api():
    payload = request.get_json(silent=True) or {}
    user_input = (payload.get("message") or "").strip()
    if not user_input:
        user_input = "Give me the full workout route for today."

    history = payload.get("history") or []
    seen_exercises = payload.get("seen_exercises") or []
    excluded_exercises = payload.get("excluded_exercises") or []

    already_done = find_exercises_user_already_did(user_input, seen_exercises)
    excluded_exercises = sorted(set(excluded_exercises + already_done))

    coach_request = user_input
    if is_replacement_request(user_input):
        excluded_for_request = sorted(set(excluded_exercises + seen_exercises))
        coach_request = (
            f"{user_input}\n\n"
            "Return exactly 1 new replacement exercise in JSON. "
            "Do not repeat any previously suggested exercise."
        )
    else:
        excluded_for_request = excluded_exercises

    try:
        context = build_user_context(USER_ID)
        response = generate_coach_response(
            context=context,
            user_request=coach_request,
            conversation_history=history,
            excluded_exercises=excluded_for_request,
        )
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500

    remember_exercises(response, seen_exercises)
    history = history[-6:] + [
        {"role": "user", "content": user_input},
        {"role": "assistant", "content": json.dumps(response)},
    ]

    if response.get("request_type") == "full_workout":
        save_workout(USER_ID, response)

    return jsonify(
        {
            "response": response,
            "history": history,
            "seen_exercises": seen_exercises,
            "excluded_exercises": excluded_exercises,
        }
    )


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
