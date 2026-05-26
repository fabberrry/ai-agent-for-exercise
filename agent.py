from db import get_user, get_workout_history ,get_last_score

def build_user_context(user_id):
    user = get_user(user_id)
    history = get_workout_history(user_id)
    last_score = get_last_score(user_id)
    last_muscles = []

    if history:
        last_workout = history[0]["workout_text"]
        last_muscles = extract_muscle_hint(last_workout)
        total_sessions = len(history)
    else:
        last_workout = "No previous workout"
        total_sessions = 0
    training_day = get_training_day(total_sessions)
    context = f"""
USER PROFILE:
Name: {user['name']}
Age: {user['age']}
Weight: {user['weight']} kg
Goal: {user['goal']}
Experience Level: {user['experience']}
Available Equipment: {user['equipment']}

TRAINING OVERVIEW:
Total Sessions Completed: {total_sessions}
Current Training Split: {training_day}

Muscle Groups Trained Recently: {", ".join(last_muscles) if last_muscles else "None"}

LAST WORKOUT SUMMARY:
{last_workout}

TASK:
Create a personalized workout for today.

---

COACHING GUIDELINES:

1. PROGRESSION:
- Increase reps, sets, or intensity if previous workout was manageable
- Keep progression gradual and realistic

2. SPLIT LOGIC:
- Push → chest, shoulders, triceps
- Pull → back, biceps
- Legs → quads, hamstrings, calves
- Rest → mobility, stretching, recovery

3. RECOVERY:
- Avoid training same muscle group on consecutive days
- Ensure at least 48 hours recovery per muscle group

4. EXPERIENCE ADAPTATION:
- Beginner (0–5 sessions): simple full-body focus, light volume
- Intermediate (6–15 sessions): structured push/pull/legs split
- Advanced (15+ sessions): optimized splits with higher volume

5. SAFETY:
- Prioritize correct form over heavy load
- Avoid excessive intensity increases

6. WORKOUT PERFORMANCE:
WORKOUT PERFORMANCE:
Last workout score (1-10): {last_score if last_score else "No data"}
---

OUTPUT REQUIREMENT:
- Structured workout (warm-up, main sets, optional cooldown)
- Clear exercises with sets and reps
- Brief reasoning for workout choices
"""

    return context


def extract_muscle_hint(workout_text):
    workout_text = workout_text.lower()

    muscles = []

    if "chest" in workout_text or "push-ups" in workout_text or "bench" in workout_text:
        muscles.append("chest")

    if "back" in workout_text or "row" in workout_text or "pull" in workout_text:
        muscles.append("back")

    if "squat" in workout_text or "leg" in workout_text or "deadlift" in workout_text:
        muscles.append("legs")

    if "shoulder" in workout_text or "press" in workout_text:
        muscles.append("shoulders")

    return muscles


def get_training_day(session_count):
    cycle = ["Push", "Pull", "Legs", "Rest"]
    return cycle[session_count % 4]