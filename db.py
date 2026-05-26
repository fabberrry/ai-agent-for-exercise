from datetime import datetime
import json
from supabase import create_client
from dotenv import load_dotenv
import os

load_dotenv()

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")

supabase = create_client(url, key)


def get_user(user_id):

    response = supabase.table("users").select("*").eq("id", user_id).execute()
    if len(response.data) == 0:
        print("❌ No user found")
        return None
    return response.data[0]



def save_workout(user_id, workout_text, score=5):
    if isinstance(workout_text, (dict, list)):
        workout_text = json.dumps(workout_text)

    response = supabase.table("workout_history").insert({
        "user_id": user_id,
        "workout_text": workout_text,
        "workout_score": score,
        "created_at": datetime.utcnow().isoformat()
    }).execute()

    return response.data
def save_workout_feedback(user_id, workout_id, score, notes=None):
    supabase.table("workout_history").update({
        "workout_score": score,
        "feedback": notes
    }).eq("id", workout_id).execute()
def get_workout_history(user_id):
    response = supabase.table("workout_history") \
        .select("*") \
        .eq("user_id", user_id) \
        .order("id", desc=True) \
        .limit(5) \
        .execute()

    return response.data
def get_last_score(user_id):
    response = supabase.table("workout_history") \
        .select("workout_score") \
        .eq("user_id", user_id) \
        .order("id", desc=True) \
        .limit(1) \
        .execute()

    if response.data:
        return response.data[0]["workout_score"]
    return None


