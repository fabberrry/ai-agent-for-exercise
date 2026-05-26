import json
import re

from agent import build_user_context
from coach import generate_coach_response
from db import save_workout


USER_ID = 5


def _remember_exercises(response, seen_exercises):
    for exercise in response.get("exercises", []):
        name = exercise.get("name")
        if name:
            seen_exercises.append(name)


def _find_exercises_user_already_did(user_input, seen_exercises):
    text = user_input.lower()
    if not re.search(r"\b(already did|done|completed|finished)\b", text):
        return []

    matches = []
    for exercise in seen_exercises:
        if exercise.lower() in text:
            matches.append(exercise)

    return matches


def _is_replacement_request(user_input):
    return bool(re.search(r"\b(already did|another|replace|different|swap)\b", user_input.lower()))


def run_chat():
    context = build_user_context(USER_ID)
    history = []
    excluded_exercises = []
    seen_exercises = []

    print("\nAI Fitness Coach")
    print("Ask for a full workout, a body part, exercise details, or replacements.")
    print("Examples:")
    print("- give me full workout route")
    print("- give me 3 bicep exercises")
    print("- explain barbell curl")
    print("- already did barbell curl, give another")
    print("Type 'exit' to stop.\n")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in {"exit", "quit", "q"}:
            print("Coach: Done.")
            break

        if not user_input:
            user_input = "Give me the full workout route for today."

        already_done = _find_exercises_user_already_did(user_input, seen_exercises)
        excluded_exercises.extend(already_done)

        coach_request = user_input
        if _is_replacement_request(user_input):
            excluded_for_request = sorted(set(excluded_exercises + seen_exercises))
            coach_request = (
                f"{user_input}\n\n"
                "Return exactly 1 new replacement exercise in JSON. "
                "Do not repeat any previously suggested exercise."
            )
        else:
            excluded_for_request = sorted(set(excluded_exercises))

        response = generate_coach_response(
            context=context,
            user_request=coach_request,
            conversation_history=history,
            excluded_exercises=excluded_for_request,
        )

        print("\nCoach JSON:")
        print(json.dumps(response, indent=2))
        print()

        _remember_exercises(response, seen_exercises)

        history.append({"role": "user", "content": user_input})
        history.append({"role": "assistant", "content": json.dumps(response)})

        if response.get("request_type") == "full_workout":
            save_workout(USER_ID, response)


if __name__ == "__main__":
    run_chat()
