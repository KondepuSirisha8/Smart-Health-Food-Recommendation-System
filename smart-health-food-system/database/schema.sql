-- Smart Health Food System - MySQL Database Schema
-- Run this file to initialize the database

CREATE DATABASE IF NOT EXISTS smart_health_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE smart_health_db;

-- ============================================================
-- TABLE 1: users
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_admin BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ============================================================
-- TABLE 2: health_profiles
-- ============================================================
CREATE TABLE IF NOT EXISTS health_profiles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    age INT,
    gender ENUM('male', 'female', 'other'),
    height_cm FLOAT,
    weight_kg FLOAT,
    bmi FLOAT,
    bmi_category VARCHAR(50),
    activity_level ENUM('sedentary', 'lightly_active', 'moderately_active', 'very_active', 'athlete') DEFAULT 'sedentary',
    medical_conditions JSON,
    allergies JSON,
    diet_preference ENUM('vegetarian', 'vegan', 'eggetarian', 'non_vegetarian', 'jain') DEFAULT 'vegetarian',
    fitness_goal ENUM('weight_loss', 'weight_gain', 'muscle_gain', 'fat_loss', 'maintenance') DEFAULT 'maintenance',
    daily_calorie_requirement FLOAT,
    bmr FLOAT,
    protein_requirement FLOAT,
    fat_requirement FLOAT,
    carb_requirement FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ============================================================
-- TABLE 3: food_items
-- ============================================================
CREATE TABLE IF NOT EXISTS food_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    food_name VARCHAR(100) NOT NULL,
    category VARCHAR(50),
    sub_category VARCHAR(50),
    calories FLOAT,
    protein FLOAT,
    fat FLOAT,
    carbohydrates FLOAT,
    fiber FLOAT,
    sodium FLOAT DEFAULT 0,
    sugar FLOAT DEFAULT 0,
    suitable_conditions JSON,
    avoid_conditions JSON,
    allergens JSON,
    diet_type JSON,
    glycemic_index INT,
    serving_size VARCHAR(50) DEFAULT '100g',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- TABLE 4: recommendations
-- ============================================================
CREATE TABLE IF NOT EXISTS recommendations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    food_id INT NOT NULL,
    recommendation_score FLOAT,
    reason TEXT,
    is_recommended BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (food_id) REFERENCES food_items(id) ON DELETE CASCADE
);

-- ============================================================
-- TABLE 5: meal_plans
-- ============================================================
CREATE TABLE IF NOT EXISTS meal_plans (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    plan_date DATE NOT NULL,
    meal_type ENUM('breakfast', 'lunch', 'dinner', 'snack'),
    food_id INT,
    food_name VARCHAR(100),
    quantity_grams FLOAT DEFAULT 100,
    calories FLOAT,
    protein FLOAT,
    fat FLOAT,
    carbohydrates FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (food_id) REFERENCES food_items(id) ON DELETE SET NULL
);

-- ============================================================
-- TABLE 6: food_logs
-- ============================================================
CREATE TABLE IF NOT EXISTS food_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    food_id INT,
    food_name VARCHAR(100) NOT NULL,
    quantity_grams FLOAT DEFAULT 100,
    meal_type ENUM('breakfast', 'lunch', 'dinner', 'snack'),
    calories FLOAT,
    protein FLOAT,
    fat FLOAT,
    carbohydrates FLOAT,
    fiber FLOAT,
    log_date DATE NOT NULL,
    log_time TIME,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (food_id) REFERENCES food_items(id) ON DELETE SET NULL
);

-- ============================================================
-- TABLE 7: admin
-- ============================================================
CREATE TABLE IF NOT EXISTS admin_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    admin_id INT NOT NULL,
    action VARCHAR(100),
    target_type VARCHAR(50),
    target_id INT,
    details TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (admin_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ============================================================
-- Indexes
-- ============================================================
CREATE INDEX idx_food_logs_user_date ON food_logs(user_id, log_date);
CREATE INDEX idx_meal_plans_user_date ON meal_plans(user_id, plan_date);
CREATE INDEX idx_recommendations_user ON recommendations(user_id);
CREATE INDEX idx_food_items_category ON food_items(category);

-- ============================================================
-- Default Admin User (password: Admin@123)
-- ============================================================
INSERT INTO users (full_name, email, password_hash, is_admin) VALUES
('Admin User', 'admin@healthfood.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMlJrs6Y/gHqVWHEXFwE9LsPJa', TRUE);
