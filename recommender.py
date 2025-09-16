# recommender.py

def get_recommendations(body_type):
    if body_type == "ectomorph":
        return {
            "exercise": "Strength training, less cardio",
            "diet": "High-protein, calorie surplus",
            "routine": "Sleep 8 hours, 4-5 gym days/week"
        }
    elif body_type == "mesomorph":
        return {
            "exercise": "Balanced weights + cardio",
            "diet": "Moderate carbs and proteins",
            "routine": "Regular sleep, 5 active days"
        }
    elif body_type == "endomorph":
        return {
            "exercise": "High cardio, circuit training",
            "diet": "Low carbs, calorie deficit",
            "routine": "Daily walking, calorie tracking"
        }
    else:
        return {
            "exercise": "General fitness advice",
            "diet": "Balanced diet",
            "routine": "Stay active daily"
        }


