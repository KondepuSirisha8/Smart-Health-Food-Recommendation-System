from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
import json

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    health_profile = db.relationship('HealthProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    food_logs = db.relationship('FoodLog', backref='user', cascade='all, delete-orphan')
    meal_plans = db.relationship('MealPlan', backref='user', cascade='all, delete-orphan')

    def get_id(self):
        return str(self.id)


class HealthProfile(db.Model):
    __tablename__ = 'health_profiles'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    age = db.Column(db.Integer)
    gender = db.Column(db.Enum('male', 'female', 'other'))
    height_cm = db.Column(db.Float)
    weight_kg = db.Column(db.Float)
    bmi = db.Column(db.Float)
    bmi_category = db.Column(db.String(50))
    activity_level = db.Column(db.String(30), default='sedentary')
    medical_conditions = db.Column(db.JSON)
    allergies = db.Column(db.JSON)
    diet_preference = db.Column(db.String(30), default='vegetarian')
    fitness_goal = db.Column(db.String(30), default='maintenance')
    daily_calorie_requirement = db.Column(db.Float)
    bmr = db.Column(db.Float)
    protein_requirement = db.Column(db.Float)
    fat_requirement = db.Column(db.Float)
    carb_requirement = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class FoodItem(db.Model):
    __tablename__ = 'food_items'
    id = db.Column(db.Integer, primary_key=True)
    food_name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50))
    sub_category = db.Column(db.String(50))
    calories = db.Column(db.Float)
    protein = db.Column(db.Float)
    fat = db.Column(db.Float)
    carbohydrates = db.Column(db.Float)
    fiber = db.Column(db.Float)
    sodium = db.Column(db.Float, default=0)
    sugar = db.Column(db.Float, default=0)
    suitable_conditions = db.Column(db.JSON)
    avoid_conditions = db.Column(db.JSON)
    allergens = db.Column(db.JSON)
    diet_type = db.Column(db.JSON)
    glycemic_index = db.Column(db.Integer)
    serving_size = db.Column(db.String(50), default='100g')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Recommendation(db.Model):
    __tablename__ = 'recommendations'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    food_id = db.Column(db.Integer, db.ForeignKey('food_items.id', ondelete='CASCADE'), nullable=False)
    recommendation_score = db.Column(db.Float)
    reason = db.Column(db.Text)
    is_recommended = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    food = db.relationship('FoodItem')


class MealPlan(db.Model):
    __tablename__ = 'meal_plans'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    plan_date = db.Column(db.Date, nullable=False)
    meal_type = db.Column(db.Enum('breakfast', 'lunch', 'dinner', 'snack'))
    food_id = db.Column(db.Integer, db.ForeignKey('food_items.id', ondelete='SET NULL'))
    food_name = db.Column(db.String(100))
    quantity_grams = db.Column(db.Float, default=100)
    calories = db.Column(db.Float)
    protein = db.Column(db.Float)
    fat = db.Column(db.Float)
    carbohydrates = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    food = db.relationship('FoodItem')


class FoodLog(db.Model):
    __tablename__ = 'food_logs'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    food_id = db.Column(db.Integer, db.ForeignKey('food_items.id', ondelete='SET NULL'))
    food_name = db.Column(db.String(100), nullable=False)
    quantity_grams = db.Column(db.Float, default=100)
    meal_type = db.Column(db.Enum('breakfast', 'lunch', 'dinner', 'snack'))
    calories = db.Column(db.Float)
    protein = db.Column(db.Float)
    fat = db.Column(db.Float)
    carbohydrates = db.Column(db.Float)
    fiber = db.Column(db.Float)
    log_date = db.Column(db.Date, nullable=False)
    log_time = db.Column(db.Time)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    food = db.relationship('FoodItem')


class AdminLog(db.Model):
    __tablename__ = 'admin_logs'
    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    action = db.Column(db.String(100))
    target_type = db.Column(db.String(50))
    target_id = db.Column(db.Integer)
    details = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
