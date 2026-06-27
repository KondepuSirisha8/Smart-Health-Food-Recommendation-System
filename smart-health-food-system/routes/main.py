from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from flask_bcrypt import Bcrypt
from models import db, User, HealthProfile, FoodItem, Recommendation, MealPlan, FoodLog
from services.nutrition import (calculate_bmi, calculate_bmr, calculate_daily_calories,
                                 calculate_macros, detect_deficiencies, calculate_health_score)
from services.recommender import generate_recommendations, generate_meal_plan
from datetime import date, datetime, timedelta
from sqlalchemy import func
import json

main_bp = Blueprint('main', __name__)
bcrypt = Bcrypt()


# ======================================================
# DASHBOARD
# ======================================================
@main_bp.route('/')
@login_required
def index():
    return redirect(url_for('dashboard.index'))


# ======================================================
# PROFILE
# ======================================================
@main_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    profile = current_user.health_profile
    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'update_personal':
            current_user.full_name = request.form.get('full_name', current_user.full_name)
            db.session.commit()
            flash('Personal info updated.', 'success')

        elif action == 'change_password':
            old_pw = request.form.get('old_password', '')
            new_pw = request.form.get('new_password', '')
            confirm = request.form.get('confirm_password', '')
            if not bcrypt.check_password_hash(current_user.password_hash, old_pw):
                flash('Old password is incorrect.', 'danger')
            elif new_pw != confirm:
                flash('New passwords do not match.', 'danger')
            elif len(new_pw) < 8:
                flash('Password must be at least 8 characters.', 'warning')
            else:
                current_user.password_hash = bcrypt.generate_password_hash(new_pw).decode('utf-8')
                db.session.commit()
                flash('Password changed successfully.', 'success')

        elif action == 'update_health':
            age = int(request.form.get('age', 25))
            gender = request.form.get('gender', 'male')
            height = float(request.form.get('height_cm', 170))
            weight = float(request.form.get('weight_kg', 70))
            activity = request.form.get('activity_level', 'sedentary')
            diet_pref = request.form.get('diet_preference', 'vegetarian')
            fitness_goal = request.form.get('fitness_goal', 'maintenance')
            conditions = request.form.getlist('medical_conditions')
            allergies = request.form.getlist('allergies')

            bmi, bmi_cat = calculate_bmi(weight, height)
            bmr = calculate_bmr(weight, height, age, gender)
            daily_cal = calculate_daily_calories(bmr, activity, fitness_goal)
            protein, fat, carbs = calculate_macros(daily_cal, fitness_goal, weight)

            if not profile:
                profile = HealthProfile(user_id=current_user.id)
                db.session.add(profile)

            profile.age = age
            profile.gender = gender
            profile.height_cm = height
            profile.weight_kg = weight
            profile.bmi = bmi
            profile.bmi_category = bmi_cat
            profile.activity_level = activity
            profile.diet_preference = diet_pref
            profile.fitness_goal = fitness_goal
            profile.medical_conditions = conditions
            profile.allergies = allergies
            profile.bmr = bmr
            profile.daily_calorie_requirement = daily_cal
            profile.protein_requirement = protein
            profile.fat_requirement = fat
            profile.carb_requirement = carbs

            db.session.commit()
            flash('Health profile updated successfully!', 'success')
            return redirect(url_for('main.profile'))

    return render_template('profile.html', profile=profile)


# ======================================================
# RECOMMENDATIONS
# ======================================================
@main_bp.route('/recommendations')
@login_required
def recommendations():
    profile = current_user.health_profile
    if not profile:
        flash('Please complete your health profile first.', 'warning')
        return redirect(url_for('main.profile'))

    food_items = FoodItem.query.filter_by(is_active=True).all()
    recs = generate_recommendations(profile, food_items, top_n=24)

    # Save/update recommendations in DB
    Recommendation.query.filter_by(user_id=current_user.id).delete()
    for food, score, reason in recs:
        rec = Recommendation(
            user_id=current_user.id,
            food_id=food.id,
            recommendation_score=score,
            reason=reason
        )
        db.session.add(rec)
    db.session.commit()

    # Group by category
    grouped = {}
    for food, score, reason in recs:
        cat = food.category or 'other'
        if cat not in grouped:
            grouped[cat] = []
        grouped[cat].append({'food': food, 'score': score, 'reason': reason})

    return render_template('recommendations.html', grouped=grouped, profile=profile, total=len(recs))


# ======================================================
# MEAL PLANNER
# ======================================================
@main_bp.route('/mealplan', methods=['GET', 'POST'])
@login_required
def mealplan():
    profile = current_user.health_profile
    if not profile:
        flash('Please complete your health profile first.', 'warning')
        return redirect(url_for('main.profile'))

    plan_date = request.args.get('date', str(date.today()))
    try:
        plan_date_obj = datetime.strptime(plan_date, '%Y-%m-%d').date()
    except ValueError:
        plan_date_obj = date.today()

    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'generate':
            # Clear existing plan for date
            MealPlan.query.filter_by(user_id=current_user.id, plan_date=plan_date_obj).delete()

            food_items = FoodItem.query.filter_by(is_active=True).all()
            meal_items = generate_meal_plan(profile, food_items, plan_date_obj)
            for item in meal_items:
                mp = MealPlan(user_id=current_user.id, **item)
                db.session.add(mp)
            db.session.commit()
            flash('Meal plan generated!', 'success')

    # Fetch plan
    plans = MealPlan.query.filter_by(user_id=current_user.id, plan_date=plan_date_obj).all()
    grouped = {'breakfast': [], 'lunch': [], 'dinner': [], 'snack': []}
    totals = {'calories': 0, 'protein': 0, 'fat': 0, 'carbohydrates': 0}
    for p in plans:
        if p.meal_type in grouped:
            grouped[p.meal_type].append(p)
        totals['calories'] += p.calories or 0
        totals['protein'] += p.protein or 0
        totals['fat'] += p.fat or 0
        totals['carbohydrates'] += p.carbohydrates or 0

    # Weekly dates
    today = date.today()
    week_dates = [today + timedelta(days=i) for i in range(7)]

    return render_template('mealplan.html', grouped=grouped, totals=totals,
                           plan_date=plan_date_obj, week_dates=week_dates, profile=profile)


# ======================================================
# FOOD TRACKER
# ======================================================
@main_bp.route('/tracker', methods=['GET', 'POST'])
@login_required
def tracker():
    profile = current_user.health_profile
    track_date = request.args.get('date', str(date.today()))
    try:
        track_date_obj = datetime.strptime(track_date, '%Y-%m-%d').date()
    except ValueError:
        track_date_obj = date.today()

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'add_log':
            food_id = request.form.get('food_id')
            food_name = request.form.get('food_name', '')
            quantity = float(request.form.get('quantity_grams', 100))
            meal_type = request.form.get('meal_type', 'lunch')
            notes = request.form.get('notes', '')

            food = None
            if food_id:
                food = FoodItem.query.get(food_id)

            if food:
                factor = quantity / 100
                log = FoodLog(
                    user_id=current_user.id,
                    food_id=food.id,
                    food_name=food.food_name,
                    quantity_grams=quantity,
                    meal_type=meal_type,
                    calories=round((food.calories or 0) * factor, 1),
                    protein=round((food.protein or 0) * factor, 1),
                    fat=round((food.fat or 0) * factor, 1),
                    carbohydrates=round((food.carbohydrates or 0) * factor, 1),
                    fiber=round((food.fiber or 0) * factor, 1),
                    log_date=track_date_obj,
                    log_time=datetime.now().time(),
                    notes=notes
                )
                db.session.add(log)
                db.session.commit()
                flash(f'{food.food_name} logged successfully!', 'success')
            elif food_name:
                cal = float(request.form.get('manual_calories', 0))
                log = FoodLog(
                    user_id=current_user.id,
                    food_name=food_name,
                    quantity_grams=quantity,
                    meal_type=meal_type,
                    calories=cal,
                    log_date=track_date_obj,
                    log_time=datetime.now().time(),
                    notes=notes
                )
                db.session.add(log)
                db.session.commit()
                flash(f'{food_name} logged!', 'success')

        elif action == 'delete_log':
            log_id = request.form.get('log_id')
            log = FoodLog.query.filter_by(id=log_id, user_id=current_user.id).first()
            if log:
                db.session.delete(log)
                db.session.commit()
                flash('Food log deleted.', 'info')

        return redirect(url_for('main.tracker', date=track_date))

    # Fetch logs for the day
    logs = FoodLog.query.filter_by(user_id=current_user.id, log_date=track_date_obj).order_by(FoodLog.log_time).all()
    totals = {'calories': 0, 'protein': 0, 'fat': 0, 'carbohydrates': 0, 'fiber': 0}
    for log in logs:
        totals['calories'] += log.calories or 0
        totals['protein'] += log.protein or 0
        totals['fat'] += log.fat or 0
        totals['carbohydrates'] += log.carbohydrates or 0
        totals['fiber'] += log.fiber or 0

    daily_target = profile.daily_calorie_requirement if profile else 2000
    remaining = max(0, (daily_target or 2000) - totals['calories'])

    # Food search for autocomplete
    food_items = FoodItem.query.filter_by(is_active=True).order_by(FoodItem.food_name).all()

    # Weekly logs for chart
    week_start = track_date_obj - timedelta(days=6)
    weekly = db.session.query(
        FoodLog.log_date, func.sum(FoodLog.calories)
    ).filter(
        FoodLog.user_id == current_user.id,
        FoodLog.log_date >= week_start,
        FoodLog.log_date <= track_date_obj
    ).group_by(FoodLog.log_date).all()
    weekly_data = {str(row[0]): round(row[1] or 0, 1) for row in weekly}

    return render_template('tracker.html', logs=logs, totals=totals, remaining=remaining,
                           track_date=track_date_obj, food_items=food_items,
                           profile=profile, weekly_data=weekly_data)


# ======================================================
# API: Food search
# ======================================================
@main_bp.route('/api/food-search')
@login_required
def api_food_search():
    q = request.args.get('q', '').strip()
    if len(q) < 2:
        return jsonify([])
    foods = FoodItem.query.filter(
        FoodItem.food_name.ilike(f'%{q}%'),
        FoodItem.is_active == True
    ).limit(10).all()
    return jsonify([{
        'id': f.id,
        'name': f.food_name,
        'category': f.category,
        'calories': f.calories,
        'protein': f.protein,
        'fat': f.fat,
        'carbohydrates': f.carbohydrates,
    } for f in foods])


# ======================================================
# WEEKLY REPORT
# ======================================================
@main_bp.route('/report')
@login_required
def report():
    profile = current_user.health_profile
    today = date.today()
    week_start = today - timedelta(days=6)

    logs = FoodLog.query.filter(
        FoodLog.user_id == current_user.id,
        FoodLog.log_date >= week_start
    ).all()

    daily_data = {}
    for i in range(7):
        d = week_start + timedelta(days=i)
        daily_data[str(d)] = {'calories': 0, 'protein': 0, 'fat': 0, 'carbs': 0, 'count': 0}

    for log in logs:
        key = str(log.log_date)
        if key in daily_data:
            daily_data[key]['calories'] += log.calories or 0
            daily_data[key]['protein'] += log.protein or 0
            daily_data[key]['fat'] += log.fat or 0
            daily_data[key]['carbs'] += log.carbohydrates or 0
            daily_data[key]['count'] += 1

    insights = detect_deficiencies(profile, logs) if profile else []
    health_score = calculate_health_score(profile, logs) if profile else 50

    return render_template('report.html', daily_data=daily_data, profile=profile,
                           insights=insights, health_score=health_score, week_start=week_start)
