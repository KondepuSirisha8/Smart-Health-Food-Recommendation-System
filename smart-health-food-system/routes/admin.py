from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, User, FoodItem, FoodLog, HealthProfile, AdminLog
from functools import wraps
from datetime import date, timedelta
from sqlalchemy import func

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Admin access required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated

@admin_bp.route('/admin')
@login_required
@admin_required
def index():
    total_users = User.query.filter_by(is_admin=False).count()
    active_users = User.query.filter_by(is_admin=False, is_active=True).count()
    total_foods = FoodItem.query.count()
    today = date.today()
    today_logs = FoodLog.query.filter_by(log_date=today).count()

    # Most common conditions
    profiles = HealthProfile.query.all()
    condition_counts = {}
    for p in profiles:
        for c in (p.medical_conditions or []):
            condition_counts[c] = condition_counts.get(c, 0) + 1
    top_conditions = sorted(condition_counts.items(), key=lambda x: x[1], reverse=True)[:5]

    # Most logged foods
    top_foods = db.session.query(
        FoodLog.food_name, func.count(FoodLog.id).label('cnt')
    ).group_by(FoodLog.food_name).order_by(func.count(FoodLog.id).desc()).limit(5).all()

    # Daily usage last 7 days
    week_start = today - timedelta(days=6)
    daily_usage = db.session.query(
        FoodLog.log_date, func.count(func.distinct(FoodLog.user_id))
    ).filter(FoodLog.log_date >= week_start).group_by(FoodLog.log_date).all()
    usage_map = {str(r[0]): r[1] for r in daily_usage}
    usage_labels = [(week_start + timedelta(days=i)).strftime('%b %d') for i in range(7)]
    usage_data = [usage_map.get(str(week_start + timedelta(days=i)), 0) for i in range(7)]

    recent_users = User.query.filter_by(is_admin=False).order_by(User.created_at.desc()).limit(5).all()

    return render_template('admin.html',
        total_users=total_users, active_users=active_users,
        total_foods=total_foods, today_logs=today_logs,
        top_conditions=top_conditions, top_foods=top_foods,
        usage_labels=usage_labels, usage_data=usage_data,
        recent_users=recent_users)

@admin_bp.route('/admin/users')
@login_required
@admin_required
def users():
    users = User.query.filter_by(is_admin=False).order_by(User.created_at.desc()).all()
    return render_template('admin_users.html', users=users)

@admin_bp.route('/admin/users/<int:uid>/toggle', methods=['POST'])
@login_required
@admin_required
def toggle_user(uid):
    user = User.query.get_or_404(uid)
    user.is_active = not user.is_active
    db.session.commit()
    status = 'activated' if user.is_active else 'blocked'
    log = AdminLog(admin_id=current_user.id, action=f'user_{status}', target_type='user', target_id=uid)
    db.session.add(log)
    db.session.commit()
    flash(f'User {user.full_name} has been {status}.', 'success')
    return redirect(url_for('admin.users'))

@admin_bp.route('/admin/users/<int:uid>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(uid):
    user = User.query.get_or_404(uid)
    name = user.full_name
    db.session.delete(user)
    log = AdminLog(admin_id=current_user.id, action='user_deleted', target_type='user', target_id=uid, details=name)
    db.session.add(log)
    db.session.commit()
    flash(f'User {name} deleted.', 'info')
    return redirect(url_for('admin.users'))

@admin_bp.route('/admin/foods')
@login_required
@admin_required
def foods():
    page = request.args.get('page', 1, type=int)
    q = request.args.get('q', '')
    query = FoodItem.query
    if q:
        query = query.filter(FoodItem.food_name.ilike(f'%{q}%'))
    foods = query.order_by(FoodItem.food_name).paginate(page=page, per_page=20)
    return render_template('admin_foods.html', foods=foods, q=q)

@admin_bp.route('/admin/foods/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_food():
    if request.method == 'POST':
        food = FoodItem(
            food_name=request.form.get('food_name'),
            category=request.form.get('category'),
            sub_category=request.form.get('sub_category'),
            calories=float(request.form.get('calories') or 0),
            protein=float(request.form.get('protein') or 0),
            fat=float(request.form.get('fat') or 0),
            carbohydrates=float(request.form.get('carbohydrates') or 0),
            fiber=float(request.form.get('fiber') or 0),
            sodium=float(request.form.get('sodium') or 0),
            sugar=float(request.form.get('sugar') or 0),
            glycemic_index=int(request.form.get('glycemic_index') or 50),
            serving_size=request.form.get('serving_size', '100g'),
            suitable_conditions=request.form.getlist('suitable_conditions'),
            avoid_conditions=request.form.getlist('avoid_conditions'),
            allergens=request.form.getlist('allergens'),
            diet_type=request.form.getlist('diet_type'),
        )
        db.session.add(food)
        log = AdminLog(admin_id=current_user.id, action='food_added', target_type='food', details=food.food_name)
        db.session.add(log)
        db.session.commit()
        flash(f'{food.food_name} added successfully!', 'success')
        return redirect(url_for('admin.foods'))
    return render_template('admin_food_form.html', food=None, action='Add')

@admin_bp.route('/admin/foods/<int:fid>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_food(fid):
    food = FoodItem.query.get_or_404(fid)
    if request.method == 'POST':
        food.food_name = request.form.get('food_name', food.food_name)
        food.category = request.form.get('category', food.category)
        food.calories = float(request.form.get('calories') or 0)
        food.protein = float(request.form.get('protein') or 0)
        food.fat = float(request.form.get('fat') or 0)
        food.carbohydrates = float(request.form.get('carbohydrates') or 0)
        food.fiber = float(request.form.get('fiber') or 0)
        food.sodium = float(request.form.get('sodium') or 0)
        food.glycemic_index = int(request.form.get('glycemic_index') or 50)
        food.suitable_conditions = request.form.getlist('suitable_conditions')
        food.avoid_conditions = request.form.getlist('avoid_conditions')
        food.allergens = request.form.getlist('allergens')
        food.diet_type = request.form.getlist('diet_type')
        log = AdminLog(admin_id=current_user.id, action='food_edited', target_type='food', target_id=fid)
        db.session.add(log)
        db.session.commit()
        flash(f'{food.food_name} updated.', 'success')
        return redirect(url_for('admin.foods'))
    return render_template('admin_food_form.html', food=food, action='Edit')

@admin_bp.route('/admin/foods/<int:fid>/delete', methods=['POST'])
@login_required
@admin_required
def delete_food(fid):
    food = FoodItem.query.get_or_404(fid)
    name = food.food_name
    db.session.delete(food)
    log = AdminLog(admin_id=current_user.id, action='food_deleted', target_type='food', target_id=fid, details=name)
    db.session.add(log)
    db.session.commit()
    flash(f'{name} deleted.', 'info')
    return redirect(url_for('admin.foods'))
