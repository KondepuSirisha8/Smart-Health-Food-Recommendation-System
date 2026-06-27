"""
Nutrition Analysis Service
Handles BMI, BMR, calorie, and macronutrient calculations
"""

def calculate_bmi(weight_kg, height_cm):
    """Calculate BMI and return value + category"""
    if not weight_kg or not height_cm:
        return None, None
    height_m = height_cm / 100
    bmi = round(weight_kg / (height_m ** 2), 1)
    if bmi < 18.5:
        category = 'Underweight'
    elif bmi < 25:
        category = 'Normal'
    elif bmi < 30:
        category = 'Overweight'
    else:
        category = 'Obese'
    return bmi, category


def calculate_bmr(weight_kg, height_cm, age, gender):
    """Mifflin-St Jeor BMR formula"""
    if gender == 'male':
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    else:
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age - 161
    return round(bmr, 0)


def calculate_daily_calories(bmr, activity_level, fitness_goal):
    """Calculate TDEE based on activity and adjust for goal"""
    activity_multipliers = {
        'sedentary': 1.2,
        'lightly_active': 1.375,
        'moderately_active': 1.55,
        'very_active': 1.725,
        'athlete': 1.9
    }
    multiplier = activity_multipliers.get(activity_level, 1.2)
    tdee = bmr * multiplier

    goal_adjustments = {
        'weight_loss': -500,
        'fat_loss': -300,
        'maintenance': 0,
        'weight_gain': +300,
        'muscle_gain': +200
    }
    adjustment = goal_adjustments.get(fitness_goal, 0)
    daily_calories = max(1200, tdee + adjustment)
    return round(daily_calories, 0)


def calculate_macros(daily_calories, fitness_goal, weight_kg):
    """Calculate protein, fat, carb requirements in grams"""
    if fitness_goal in ['muscle_gain', 'weight_gain']:
        protein_ratio = 0.30
        fat_ratio = 0.25
        carb_ratio = 0.45
    elif fitness_goal in ['weight_loss', 'fat_loss']:
        protein_ratio = 0.35
        fat_ratio = 0.30
        carb_ratio = 0.35
    else:
        protein_ratio = 0.25
        fat_ratio = 0.30
        carb_ratio = 0.45

    protein_g = round((daily_calories * protein_ratio) / 4, 1)
    fat_g = round((daily_calories * fat_ratio) / 9, 1)
    carb_g = round((daily_calories * carb_ratio) / 4, 1)

    # Clamp protein to at least 0.8g per kg body weight
    protein_g = max(protein_g, round(weight_kg * 0.8, 1))

    return protein_g, fat_g, carb_g


def detect_deficiencies(profile, recent_logs):
    """Detect potential nutritional deficiencies based on intake"""
    insights = []
    conditions = profile.medical_conditions or []

    if not recent_logs:
        return [
            "Start logging your meals to get personalized health insights.",
            "Track your food intake daily for accurate nutrition analysis."
        ]

    total_protein = sum(log.protein or 0 for log in recent_logs)
    total_fiber = sum(log.fiber or 0 for log in recent_logs)
    total_calories = sum(log.calories or 0 for log in recent_logs)
    days = max(1, len(set(str(log.log_date) for log in recent_logs)))

    avg_protein = total_protein / days
    avg_fiber = total_fiber / days
    avg_calories = total_calories / days

    if profile.protein_requirement and avg_protein < profile.protein_requirement * 0.7:
        insights.append(f"⚠️ Low protein intake detected. Aim for {profile.protein_requirement}g/day. Add dal, paneer, eggs or chicken.")
    if avg_fiber < 20:
        insights.append("⚠️ Low fiber intake. Include more vegetables, fruits, and whole grains.")
    if 'anemia' in conditions:
        insights.append("🩸 Iron-rich foods recommended: spinach, dates, jaggery, lentils.")
    if 'diabetes' in conditions:
        insights.append("🩺 Monitor carbohydrate intake closely. Prefer low glycemic index foods.")
    if 'hypertension' in conditions:
        insights.append("💊 Reduce sodium intake. Avoid processed foods and pickles.")
    if profile.daily_calorie_requirement and avg_calories < profile.daily_calorie_requirement * 0.8:
        insights.append("⚡ You're eating below your calorie target. Ensure adequate nutrition.")
    if not insights:
        insights.append("✅ Your nutrition looks balanced! Keep maintaining healthy habits.")

    return insights


def calculate_health_score(profile, recent_logs):
    """Calculate an overall health score 0-100"""
    score = 50  # base
    bmi = profile.bmi or 22
    if 18.5 <= bmi <= 24.9:
        score += 20
    elif 25 <= bmi <= 27:
        score += 10
    elif bmi < 18.5:
        score += 5

    if recent_logs:
        days = max(1, len(set(str(log.log_date) for log in recent_logs)))
        if days >= 7:
            score += 15
        elif days >= 3:
            score += 8

        avg_protein = sum(log.protein or 0 for log in recent_logs) / days
        if profile.protein_requirement and avg_protein >= profile.protein_requirement * 0.8:
            score += 15

    return min(100, max(0, score))
