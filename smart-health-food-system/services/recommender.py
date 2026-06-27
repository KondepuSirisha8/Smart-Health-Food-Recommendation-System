"""
AI Food Recommendation Engine
Rule-based + scoring system for personalized food recommendations
"""

# Condition rules: conditions -> lists of suitable/avoid food keywords
CONDITION_RULES = {
    'diabetes': {
        'prefer_categories': ['breakfast', 'protein', 'vegetable', 'healthy'],
        'prefer_gi': 'low',  # glycemic index < 55
        'avoid_keywords': ['biryani', 'meetha', 'sweet', 'sugar', 'haleem'],
        'boost_keywords': ['oats', 'millet', 'brown rice', 'sprouts', 'dal', 'green'],
    },
    'hypertension': {
        'prefer_categories': ['breakfast', 'vegetable', 'fruit', 'healthy'],
        'avoid_high_sodium': True,
        'boost_keywords': ['banana', 'spinach', 'oats', 'dal', 'ragi', 'fruit'],
    },
    'obesity': {
        'prefer_low_cal': True,
        'boost_keywords': ['salad', 'sprouts', 'soup', 'millet', 'oats', 'vegetable'],
        'avoid_keywords': ['biryani', 'haleem', 'meetha', 'vada', 'fried'],
    },
    'heart_disease': {
        'avoid_high_fat': True,
        'boost_keywords': ['oats', 'fish', 'flaxseed', 'walnut', 'spinach', 'fruit', 'dal'],
        'avoid_keywords': ['biryani', 'haleem', 'meetha', 'fried'],
    },
    'underweight': {
        'prefer_high_cal': True,
        'boost_keywords': ['paneer', 'nuts', 'banana', 'rice', 'dal', 'egg', 'chicken', 'biryani'],
    },
    'anemia': {
        'boost_keywords': ['spinach', 'dates', 'jaggery', 'lentil', 'dal', 'drumstick', 'beetroot'],
    },
    'thyroid': {
        'boost_keywords': ['eggs', 'fish', 'seafood', 'whole grain', 'nuts'],
        'avoid_keywords': ['soy', 'cabbage', 'cauliflower'],
    },
    'kidney_disease': {
        'avoid_high_protein': True,
        'avoid_keywords': ['dal', 'sprouts', 'nuts', 'dry fruits'],
        'boost_keywords': ['rice', 'apple', 'cabbage', 'cauliflower'],
    },
}

GOAL_RULES = {
    'weight_loss': {'prefer_low_cal': True, 'prefer_high_protein': True},
    'fat_loss': {'prefer_low_cal': True, 'prefer_high_protein': True},
    'weight_gain': {'prefer_high_cal': True},
    'muscle_gain': {'prefer_high_protein': True},
    'maintenance': {},
}

DIET_FILTERS = {
    'vegetarian': ['veg', 'vegetarian'],
    'vegan': ['vegan'],
    'eggetarian': ['veg', 'vegetarian', 'eggetarian'],
    'non_vegetarian': ['veg', 'vegetarian', 'eggetarian', 'non-veg'],
    'jain': ['jain', 'vegan'],
}


def score_food(food, profile):
    """Score a food item 0-100 for the given health profile"""
    score = 50
    conditions = profile.medical_conditions or []
    allergies = profile.allergies or []
    diet_pref = profile.diet_preference or 'vegetarian'
    fitness_goal = profile.fitness_goal or 'maintenance'
    bmi_category = profile.bmi_category or 'Normal'

    food_name_lower = (food.food_name or '').lower()
    food_allergens = food.allergens or []
    food_diet_types = food.diet_type or []
    food_suitable = food.suitable_conditions or []
    food_avoid = food.avoid_conditions or []
    food_cal = food.calories or 0
    food_protein = food.protein or 0
    food_gi = food.glycemic_index or 55
    food_sodium = food.sodium or 0
    food_fat = food.fat or 0

    # --- Allergy check (hard disqualify) ---
    for allergy in allergies:
        if allergy.lower() in [a.lower() for a in food_allergens]:
            return -1  # Never recommend

    # --- Diet type filter ---
    allowed_diets = DIET_FILTERS.get(diet_pref, ['veg', 'vegetarian'])
    food_diet_lower = [d.lower() for d in food_diet_types]
    if not any(d in food_diet_lower for d in allowed_diets):
        if diet_pref != 'non_vegetarian':
            return -1

    # --- Condition scoring ---
    for condition in conditions:
        rules = CONDITION_RULES.get(condition, {})

        for keyword in rules.get('boost_keywords', []):
            if keyword in food_name_lower:
                score += 15

        for keyword in rules.get('avoid_keywords', []):
            if keyword in food_name_lower:
                score -= 25

        if rules.get('prefer_gi') == 'low' and food_gi < 55:
            score += 10
        elif rules.get('prefer_gi') == 'low' and food_gi > 70:
            score -= 20

        if rules.get('avoid_high_sodium') and food_sodium > 400:
            score -= 15

        if rules.get('avoid_high_fat') and food_fat > 15:
            score -= 10

        if rules.get('avoid_high_protein') and food_protein > 20:
            score -= 20

        if rules.get('prefer_low_cal') and food_cal < 200:
            score += 10
        elif rules.get('prefer_high_cal') and food_cal > 300:
            score += 10

        if condition in [sc.lower() for sc in food_suitable]:
            score += 20
        if condition in [ac.lower() for ac in food_avoid]:
            score -= 30

    # --- Goal scoring ---
    goal_rule = GOAL_RULES.get(fitness_goal, {})
    if goal_rule.get('prefer_low_cal') and food_cal < 200:
        score += 8
    if goal_rule.get('prefer_high_cal') and food_cal > 300:
        score += 8
    if goal_rule.get('prefer_high_protein') and food_protein > 15:
        score += 10

    # --- BMI scoring ---
    if bmi_category == 'Obese' and food_cal > 400:
        score -= 10
    if bmi_category == 'Underweight' and food_cal > 250:
        score += 5

    return max(0, min(100, score))


def generate_recommendations(profile, food_items, top_n=20):
    """Generate top N food recommendations for the user"""
    scored = []
    for food in food_items:
        if not food.is_active:
            continue
        s = score_food(food, profile)
        if s >= 0:
            reason = build_reason(food, profile, s)
            scored.append((food, s, reason))

    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:top_n]


def build_reason(food, profile, score):
    """Build a human-readable reason for the recommendation"""
    conditions = profile.medical_conditions or []
    food_name_lower = (food.food_name or '').lower()
    reasons = []

    if score >= 80:
        reasons.append("Highly recommended for your health profile")
    elif score >= 60:
        reasons.append("Good choice for your goals")

    if 'diabetes' in conditions and food.glycemic_index and food.glycemic_index < 55:
        reasons.append("low glycemic index (diabetes-friendly)")
    if 'hypertension' in conditions and (food.sodium or 0) < 200:
        reasons.append("low sodium (heart-friendly)")
    if profile.fitness_goal == 'weight_loss' and (food.calories or 0) < 200:
        reasons.append("low in calories")
    if profile.fitness_goal in ['muscle_gain', 'weight_gain'] and (food.protein or 0) > 15:
        reasons.append("high protein")
    if (food.fiber or 0) > 5:
        reasons.append("rich in fiber")

    return "Suitable because: " + ", ".join(reasons) if reasons else "Matches your dietary preferences"


def generate_meal_plan(profile, food_items, plan_date):
    """Generate a one-day meal plan"""
    daily_cal = profile.daily_calorie_requirement or 2000

    # Target calories per meal
    meal_targets = {
        'breakfast': daily_cal * 0.25,
        'lunch': daily_cal * 0.35,
        'dinner': daily_cal * 0.30,
        'snack': daily_cal * 0.10,
    }

    # Filter food by category
    breakfast_foods = [f for f in food_items if f.is_active and f.category in ['breakfast', 'healthy']]
    lunch_foods = [f for f in food_items if f.is_active and f.category in ['lunch', 'rice', 'curry']]
    dinner_foods = [f for f in food_items if f.is_active and f.category in ['dinner', 'roti', 'soup']]
    snack_foods = [f for f in food_items if f.is_active and f.category in ['snack', 'fruit', 'protein']]

    # Score each list
    def pick_best(foods, target_cal):
        scored = []
        for food in foods:
            s = score_food(food, profile)
            if s >= 0:
                scored.append((food, s))
        scored.sort(key=lambda x: x[1], reverse=True)
        return [x[0] for x in scored[:3]] if scored else []

    meal_plan = []
    from datetime import date

    for meal_type, foods_pool in [
        ('breakfast', breakfast_foods),
        ('lunch', lunch_foods),
        ('dinner', dinner_foods),
        ('snack', snack_foods),
    ]:
        target = meal_targets[meal_type]
        best = pick_best(foods_pool, target)
        for food in best[:2]:  # 2 items per meal
            # Calculate quantity to hit target
            if food.calories and food.calories > 0:
                qty = round((target / len(best[:2])) / food.calories * 100, 0)
                qty = max(50, min(400, qty))
            else:
                qty = 100
            factor = qty / 100
            meal_plan.append({
                'meal_type': meal_type,
                'food_id': food.id,
                'food_name': food.food_name,
                'quantity_grams': qty,
                'calories': round((food.calories or 0) * factor, 1),
                'protein': round((food.protein or 0) * factor, 1),
                'fat': round((food.fat or 0) * factor, 1),
                'carbohydrates': round((food.carbohydrates or 0) * factor, 1),
                'plan_date': plan_date,
            })

    return meal_plan
