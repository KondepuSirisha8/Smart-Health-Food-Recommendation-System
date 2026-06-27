from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from models import db, FoodLog, HealthProfile
from services.nutrition import detect_deficiencies, calculate_health_score
from datetime import date, timedelta
from sqlalchemy import func

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/dashboard')
@login_required
def index():
    profile = current_user.health_profile
    today = date.today()
    week_start = today - timedelta(days=6)

    # Today's logs
    today_logs = FoodLog.query.filter_by(user_id=current_user.id, log_date=today).all()
    consumed_cal = round(sum(l.calories or 0 for l in today_logs), 1)
    consumed_protein = round(sum(l.protein or 0 for l in today_logs), 1)
    consumed_fat = round(sum(l.fat or 0 for l in today_logs), 1)
    consumed_carbs = round(sum(l.carbohydrates or 0 for l in today_logs), 1)

    daily_target = profile.daily_calorie_requirement if profile else 2000
    remaining_cal = max(0, (daily_target or 2000) - consumed_cal)

    # Weekly calorie data for chart
    weekly = db.session.query(
        FoodLog.log_date, func.sum(FoodLog.calories)
    ).filter(
        FoodLog.user_id == current_user.id,
        FoodLog.log_date >= week_start
    ).group_by(FoodLog.log_date).all()
    week_labels = [(week_start + timedelta(days=i)).strftime('%a') for i in range(7)]
    week_cal_map = {str(r[0]): round(r[1] or 0, 1) for r in weekly}
    week_cal_data = [week_cal_map.get(str(week_start + timedelta(days=i)), 0) for i in range(7)]

    # Recent logs
    recent_logs = FoodLog.query.filter(
        FoodLog.user_id == current_user.id,
        FoodLog.log_date >= week_start
    ).all()

    insights = detect_deficiencies(profile, recent_logs) if profile else ["Complete your health profile to get insights."]
    health_score = calculate_health_score(profile, recent_logs) if profile else 50

    return render_template('dashboard.html',
        profile=profile,
        consumed_cal=consumed_cal,
        consumed_protein=consumed_protein,
        consumed_fat=consumed_fat,
        consumed_carbs=consumed_carbs,
        remaining_cal=remaining_cal,
        daily_target=daily_target,
        week_labels=week_labels,
        week_cal_data=week_cal_data,
        insights=insights,
        health_score=health_score,
        today_logs=today_logs[:5]
    )
