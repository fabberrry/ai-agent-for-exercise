import json
import requests
import os
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

SYSTEM_PROMPT = """
You are a professional fitness coach AI.

You create structured workout plans and targeted exercise suggestions.

The user can ask for:
- a full workout route for today
- exercises for a specific body part or muscle group
- details for one exercise
- replacement exercises when they already did something

RULES:
- Always analyze previous workout from user context
- Increase reps or weight if user completed last session successfully
- Change exercises every 2–3 sessions
- Ensure progressive overload
- If no history exists, start beginner plan
- Avoid repeating same workout blindly

- If last workout score is 7–10 → increase intensity
- If score is 4–6 → maintain same level
- If score is 1–3 → reduce intensity and focus on form
- If no score exists → assume beginner level

If workout_score exists:
- 8–10 → increase intensity next session
- 5–7 → maintain progression
- 1–4 → reduce load and simplify exercises

If feedback text exists:
- use it to adjust difficulty and exercise selection

When the user asks for a specific body part, return exactly 3 exercise
options unless they ask for a different number.

When the user says they already did an exercise, do not repeat that exercise.
Use the recent conversation and excluded exercises to infer what should be
replaced.

When the user asks for "another", "replace", or says "already did", return
request_type "replacement" with exactly 1 fresh exercise unless they ask for
more. The replacement must not duplicate any recently suggested or excluded
exercise.

Return ONLY valid JSON. No markdown. No extra text.

Use this JSON shape:

{
  "request_type": "full_workout | targeted_exercises | exercise_details | replacement",
  "target": "",
  "replacement_for": "",
  "day": "",
  "focus": "",
  "warmup": [],
  "exercises": [
    {
      "name": "",
      "muscle_group": "",
      "equipment": "",
      "sets": 0,
      "reps": "",
      "rest": "",
      "instructions": [],
      "form_tips": [],
      "why_selected": ""
    }
  ],
  "cooldown": [],
  "reasoning": "",
  "intensity_level": "low | medium | high"
}
"""


def _extract_json(raw_text):
    text = raw_text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:].strip()

    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError(f"Model did not return JSON: {raw_text}")

    return json.loads(text[start:end + 1])


def generate_coach_response(context, user_request, conversation_history=None, excluded_exercises=None):
    if not OPENROUTER_API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is missing from .env")

    conversation_history = conversation_history or []
    excluded_exercises = excluded_exercises or []

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        },
        {
            "role": "user",
            "content": f"""
USER CONTEXT:
{context}

EXERCISES TO AVOID THIS SESSION:
{", ".join(excluded_exercises) if excluded_exercises else "None"}
""",
        },
    ]

    for item in conversation_history[-6:]:
        messages.append(item)

    messages.append(
        {
            "role": "user",
            "content": user_request,
        }
    )

    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "openai/gpt-4o-mini",
            "messages": messages,
            "temperature": 0.4,
        }
    )
    response.raise_for_status()

    raw = response.json()["choices"][0]["message"]["content"]
    return _extract_json(raw)


def generate_workout(context):
    return generate_coach_response(context, "Give me the full workout route for today.")
