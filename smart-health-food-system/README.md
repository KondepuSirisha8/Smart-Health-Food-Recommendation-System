# 🥗 Smart Health-Aware Food Recommendation System

A complete full-stack AI-powered food recommendation web application built with **Python Flask**, **MySQL**, **Bootstrap 5**, and **Chart.js**.

---

## 🌟 Features

| Module | Features |
|--------|----------|
| **Authentication** | Register, Login, Logout, Password Hashing (bcrypt), Session Management |
| **Health Profile** | BMI, BMR, Calorie Calculator, Medical Conditions, Allergies, Diet Preference, Fitness Goals |
| **AI Recommendations** | Rule-based engine, Food scoring, Condition-aware, Allergy filtering, 300+ Indian foods |
| **Meal Planner** | Daily/Weekly plan generation, Calorie-balanced meals, One-click log |
| **Food Tracker** | Daily food log, Autocomplete search, Manual entry, Calorie & Macro tracking |
| **Reports & Analytics** | Weekly charts, Health score, AI insights, Nutritional deficiency detection |
| **Admin Panel** | User management, Food database CRUD, Usage analytics |

---

## 🛠️ Tech Stack

- **Backend:** Python 3.10+, Flask 3.0, Flask-SQLAlchemy, Flask-Login, Flask-Bcrypt
- **Database:** MySQL (via PyMySQL)
- **Frontend:** HTML5, CSS3, Bootstrap 5.3, JavaScript ES6, Chart.js 4.4
- **AI/ML:** Rule-based recommendation engine (Pandas, NumPy, Scikit-Learn ready)
- **Libraries:** python-dotenv, cryptography

---

## 📁 Project Structure

```
smart-health-food-system/
├── app.py                   # Main Flask application entry point
├── config.py                # Configuration (DB, secrets)
├── requirements.txt         # Python dependencies
├── .env.example             # Environment variables template
├── models/
│   └── __init__.py          # SQLAlchemy ORM models (7 tables)
├── routes/
│   ├── auth.py              # Register / Login / Logout
│   ├── main.py              # Profile, Recommendations, Meal Plan, Tracker
│   ├── dashboard.py         # Dashboard with analytics
│   └── admin.py             # Admin panel routes
├── services/
│   ├── nutrition.py         # BMI, BMR, Calorie, Macro calculators
│   └── recommender.py       # AI food recommendation engine
├── dataset/
│   └── food_data.py         # 300+ Indian food items dataset
├── templates/
│   ├── base.html            # Base layout with sidebar
│   ├── login.html           # Login page
│   ├── register.html        # Registration page
│   ├── dashboard.html       # Main dashboard
│   ├── profile.html         # Health profile management
│   ├── recommendations.html # AI food recommendations
│   ├── mealplan.html        # Meal planner
│   ├── tracker.html         # Food intake tracker
│   ├── report.html          # Weekly health report
│   ├── admin.html           # Admin dashboard
│   ├── admin_users.html     # User management
│   ├── admin_foods.html     # Food database management
│   └── admin_food_form.html # Add/Edit food form
├── static/
│   ├── css/style.css        # Complete custom stylesheet
│   └── js/app.js            # JavaScript functionality
└── database/
    └── schema.sql           # MySQL schema with all tables
```

---

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.10+
- MySQL 8.0+
- pip

### Step 1: Clone / Extract the Project
```bash
cd smart-health-food-system
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Database

Create MySQL database:
```sql
CREATE DATABASE smart_health_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Or run the full schema:
```bash
mysql -u root -p < database/schema.sql
```

### Step 5: Configure Environment Variables
```bash
cp .env.example .env
```

Edit `.env`:
```
SECRET_KEY=your-secret-key-here
DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost/smart_health_db
DEBUG=True
```

### Step 6: Run the Application
```bash
python app.py
```

Visit: **http://localhost:5000**

---

## 🔑 Default Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@healthfood.com | Admin@123 |

> **Note:** The food database (300+ items) is auto-seeded on first run.

---

## 🗄️ Database Schema

| Table | Description |
|-------|-------------|
| `users` | User accounts with bcrypt passwords |
| `health_profiles` | BMI, conditions, allergies, diet preferences |
| `food_items` | 300+ Indian foods with nutrition data |
| `recommendations` | AI-generated food recommendations per user |
| `meal_plans` | Daily meal plans |
| `food_logs` | Daily food intake tracking |
| `admin_logs` | Admin action audit trail |

---

## 🤖 AI Recommendation Engine

The recommendation engine uses a **rule-based scoring system**:

1. **Allergy Filter** — Hard eliminates allergen foods (score = -1)
2. **Diet Filter** — Filters by vegetarian/vegan/non-veg preference
3. **Condition Scoring** — Boosts/penalizes foods based on medical conditions
4. **Goal Scoring** — Adjusts score for weight loss/gain/muscle goals
5. **BMI Scoring** — Fine-tunes based on current BMI category
6. **GI Index** — Promotes low-GI foods for diabetes
7. **Final Ranking** — Top 24 foods displayed with reasons

---

## 🍽️ Food Database

**300+ Indian foods** across categories:
- South Indian (Idli, Dosa, Sambar, Rasam...)
- North Indian (Dal Makhani, Rajma, Chapati...)
- Hyderabadi Special (Biryani, Haleem, Mirchi Ka Salan...)
- Andhra Foods (Pesarattu, Gongura Pappu, Gutti Vankaya...)
- Millets & Healthy Foods (Ragi, Jowar, Bajra, Quinoa...)
- Fruits, Vegetables, Protein Foods, Snacks & more

---

## 📊 Health Calculations

- **BMI** = Weight(kg) / Height²(m)
- **BMR** = Mifflin-St Jeor Formula
- **TDEE** = BMR × Activity Multiplier
- **Daily Calories** = TDEE ± Goal Adjustment
- **Macros** = Based on goal ratios (protein/fat/carb split)

---

## 🔗 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET/POST | `/login` | User login |
| GET/POST | `/register` | User registration |
| GET | `/logout` | Logout |
| GET | `/dashboard` | Main dashboard |
| GET/POST | `/profile` | Health profile management |
| GET | `/recommendations` | AI food recommendations |
| GET/POST | `/mealplan` | Meal planner |
| GET/POST | `/tracker` | Food intake tracker |
| GET | `/report` | Weekly health report |
| GET | `/api/food-search` | JSON food search autocomplete |
| GET/POST | `/admin` | Admin dashboard |
| GET | `/admin/users` | User management |
| GET/POST | `/admin/foods` | Food database management |

---

## 👨‍💻 Development Notes

- All passwords are hashed using **bcrypt** (12 rounds)
- Session management via **Flask-Login**
- AJAX food search via **Fetch API**
- Charts powered by **Chart.js 4.4**
- Responsive design with **Bootstrap 5.3**
- Auto-seeding of food data on first run

---

## 📝 License

This project is created for educational/academic purposes as a final-year major project.

---

## 🙏 Credits

Built with ❤️ using Flask, Bootstrap, and Chart.js  
Indian Food Dataset curated
