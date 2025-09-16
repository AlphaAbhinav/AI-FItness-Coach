import streamlit as st
from extract_features import extract_keypoints_yolo as extract_keypoints
from recommender import get_recommendations
import joblib
import datetime
import random
import os
import json
import hashlib
from PIL import Image, ImageDraw
import matplotlib.pyplot as plt

model = joblib.load("body_type_classifier.pkl")

st.set_page_config(page_title="AI Fitness Coach", layout="centered")

with open("style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# --- Authentication System ---
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def load_users():
    if os.path.exists("users.json"):
        with open("users.json", "r") as f:
            return json.load(f)
    return {}

def save_user(username, password):
    users = load_users()
    users[username] = hash_password(password)
    with open("users.json", "w") as f:
        json.dump(users, f)

def register():
    st.title("📝 Register for AI Fitness Coach")
    username = st.text_input("Choose a username")
    password = st.text_input("Choose a password", type="password")
    confirm = st.text_input("Confirm password", type="password")
    if st.button("Register"):
        if password != confirm:
            st.error("Passwords do not match!")
        else:
            users = load_users()
            if username in users:
                st.error("Username already exists.")
            else:
                save_user(username, password)
                st.success("Registration successful! Please go to Login page.")

def login():
    st.title("🔐 Login to AI Fitness Coach")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        users = load_users()
        if username in users and users[username] == hash_password(password):
            st.session_state.logged_in = True
            st.session_state.username = username
            st.session_state.last_login = str(datetime.datetime.now())
            st.session_state.xp = random.randint(10, 100)
            st.session_state.streak = random.randint(1, 7)
            st.success("Login successful!")
        else:
            st.error("Invalid credentials.")

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = None
if "last_login" not in st.session_state:
    st.session_state.last_login = "Not Available"

page = st.sidebar.selectbox("Navigate", ["Login", "Register", "AI Fitness Coach"])

if page == "Register":
    register()
    st.stop()
elif page == "Login":
    login()
    st.stop()
elif not st.session_state.logged_in:
    st.warning("🔒 Please log in from the Login Page to access the AI Fitness Coach.")
    st.stop()

st.title(f"🤖 Welcome, {st.session_state.username}!")
st.caption(f"🕓 Last login: {st.session_state.last_login}")
st.markdown(f"🎮 XP: **{st.session_state.get('xp', 0)}** | 🔥 Streak: **{st.session_state.get('streak', 0)} days**")

uploaded_file = st.file_uploader("📤 Upload full-body photo", type=["jpg", "png", "jpeg"])
age = st.number_input("🎂 Age", min_value=10, max_value=80)
weight = st.number_input("⚖️ Weight (kg)", min_value=30, max_value=200)
height = st.number_input("📏 Height (cm)", min_value=100, max_value=220)
goal = st.selectbox("🎯 Fitness Goal", ["Weight Loss", "Muscle Gain", "General Fitness"])
intensity = st.selectbox("🔥 Workout Intensity", ["Low", "Moderate", "High"])

# --- Utilities ---
def draw_keypoints(image_path, keypoints):
    img = Image.open(image_path)
    draw = ImageDraw.Draw(img)
    for i in range(0, len(keypoints), 2):
        x, y = keypoints[i], keypoints[i+1]
        draw.ellipse((x-4, y-4, x+4, y+4), fill="red")
    return img

def calculate_water_intake(weight):
    return round(weight * 35 / 1000, 2)

def estimate_calories_burned(weight, minutes, intensity):
    met_values = {"Low": 4, "Moderate": 6, "High": 8.5}
    met = met_values[intensity]
    return round((met * weight * minutes) / 60, 1)

def get_auto_workout_time(body_type, intensity):
    base = {"ectomorph": 45, "mesomorph": 60, "endomorph": 75}
    mod = {"Low": -10, "Moderate": 0, "High": 15}
    return max(20, base.get(body_type, 60) + mod.get(intensity, 0))

def ai_exercise_suggestions(body_type):
    suggestions = {
        "ectomorph": "🏋️ Compound Lifts, Dumbbell Press, Low Cardio",
        "mesomorph": "💪 Full Body, Moderate Cardio, Push-ups",
        "endomorph": "🏃 HIIT, Brisk Walk, Bodyweight Training"
    }
    return suggestions.get(body_type, "Stay consistent and train smart!")

def map_body_type_label(label):
    if label == "ectomorph":
        return "Skinny"
    elif label == "mesomorph":
        return "Moderate"
    elif label == "endomorph":
        return "Chubby"
    return label

def weekly_plan(goal):
    plans = {
        "Weight Loss": ["Cardio + Core", "HIIT", "Recovery + Stretch", "Strength Training", "Cardio", "Yoga", "Rest"],
        "Muscle Gain": ["Chest + Triceps", "Back + Biceps", "Leg Day", "Shoulders", "Core Blast", "Arms", "Rest"],
        "General Fitness": ["Full Body HIIT", "Cardio + Abs", "Strength + Yoga", "Mobility", "Stretching", "Cycling", "Rest"]
    }
    return plans.get(goal, ["Workout"]*3 + ["Rest"])

exercise_examples = {
    "Cardio + Core": ["Jumping Jacks", "High Knees", "Plank Twists"],
    "HIIT": ["Burpees", "Mountain Climbers", "Jump Squats"],
    "Chest + Triceps": ["Push-ups", "Bench Press", "Triceps Dips"],
    "Back + Biceps": ["Pull-ups", "Bent Over Rows", "Bicep Curls"],
    "Leg Day": ["Squats", "Lunges", "Calf Raises"],
    "Shoulders": ["Shoulder Press", "Lateral Raises", "Front Raises"],
    "Core Blast": ["Plank", "Leg Raises", "Russian Twists"],
    "Arms": ["Hammer Curls", "Tricep Kickbacks", "Concentration Curls"],
    "Yoga": ["Sun Salutation", "Cobra Pose", "Child’s Pose"],
    "Stretching": ["Toe Touch", "Quad Stretch", "Shoulder Stretch"],
    "Strength Training": ["Deadlifts", "Bench Press", "Overhead Press", "Pull-ups"],
    "Recovery + Stretch": ["Cat-Cow Stretch", "Hamstring Stretch", "Neck Rolls"],
    "Full Body HIIT": ["Burpees", "Squat Jumps", "Push-up to Plank"],
    "Cardio + Abs": ["Jump Rope", "Bicycle Crunches", "Mountain Climbers"],
    "Strength + Yoga": ["Squats", "Downward Dog", "Cobra Pose"],
    "Mobility": ["Hip Circles", "Arm Swings", "Ankle Rolls"],
    "Cycling": ["Outdoor Cycling", "Stationary Bike", "Sprints"]
}

if st.button("Get Fitness Plan"):
    if uploaded_file and age and weight and height:
        with open("temp.jpg", "wb") as f:
            f.write(uploaded_file.read())

        keypoints = extract_keypoints("temp.jpg")
        st.image(draw_keypoints("temp.jpg", keypoints), caption="📍 Detected Keypoints")

        if keypoints:
            user_data = keypoints + [age, weight, height]
            if len(user_data) != 37:
                st.error(f"Feature length mismatch. Expected 37, got {len(user_data)}")
                st.stop()

            body_type = model.predict([user_data])[0]
            readable_body_type = map_body_type_label(body_type)
            st.success(f"Detected Body Type: **{readable_body_type}**")

            workout_minutes = get_auto_workout_time(body_type, intensity)
            calories = estimate_calories_burned(weight, workout_minutes, intensity)
            water = calculate_water_intake(weight)

            st.info(f"🚰 Water: {water} L/day")
            st.info(f"🔥 Calories Burned: {calories} kcal")
            st.info(f"🕒 Workout Duration: {workout_minutes} min")

            rec = get_recommendations(body_type)

            st.subheader("🏋️ Exercise Plan")
            st.write(rec["exercise"])
            st.markdown(f"**💬 AI Suggestion:** {ai_exercise_suggestions(body_type)}")

            st.subheader("🥗 Diet Plan")
            st.write(rec["diet"])

            st.subheader("📅 Daily Routine")
            st.write(rec["routine"])

            st.subheader("🗓️ Weekly Workout Plan with Exercises")
            for i, (day, act) in enumerate(zip(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], weekly_plan(goal))):
                with st.expander(f"{day} - {act}"):
                    st.write("Exercises:")
                    for ex in exercise_examples.get(act, ["Rest"]):
                        st.markdown(f"✅ {ex}")
        else:
            st.error("Could not detect body. Try a clearer full-body photo.")
    else:
        st.warning("Please fill all fields and upload a photo.")

# --- End ---
st.markdown("---")
st.caption("AI Fitness Coach | Enhanced with ML, Visuals, and Exercises")
