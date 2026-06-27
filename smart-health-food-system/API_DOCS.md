# API Documentation

## Base URL
`http://localhost:5000`

---

## Authentication Endpoints

### POST /login
Login with email and password.
**Body (form):** `email`, `password`
**Response:** Redirect to dashboard or error flash.

### POST /register
Register a new user.
**Body (form):** `full_name`, `email`, `password`, `confirm_password`
**Response:** Redirect to login on success.

### GET /logout
Logout the current user.
**Response:** Redirect to login.

---

## User Endpoints (Login Required)

### GET /dashboard
Returns dashboard with calorie stats, weekly chart data, health insights.

### GET /profile
Returns health profile form with current data.

### POST /profile
Update health profile. Actions:
- `action=update_health` — Save health stats (age, height, weight, conditions, etc.)
- `action=update_personal` — Update name
- `action=change_password` — Change password

### GET /recommendations
Returns AI-generated food recommendations (top 24) grouped by category.

### GET /mealplan?date=YYYY-MM-DD
Returns meal plan for given date.

### POST /mealplan?date=YYYY-MM-DD
**Body:** `action=generate` — Generate and save new meal plan.

### GET /tracker?date=YYYY-MM-DD
Returns food logs for given date.

### POST /tracker?date=YYYY-MM-DD
Actions:
- `action=add_log` — Log a food item
- `action=delete_log` — Delete a log entry

### GET /report
Returns 7-day health report with charts data.

---

## JSON API

### GET /api/food-search?q=query
Search food items by name.
**Response:**
```json
[
  {
    "id": 1,
    "name": "Idli",
    "category": "breakfast",
    "calories": 39,
    "protein": 2,
    "fat": 0.3,
    "carbohydrates": 8
  }
]
```

---

## Admin Endpoints (Admin Login Required)

### GET /admin — Admin dashboard
### GET /admin/users — List all users
### POST /admin/users/<id>/toggle — Block/activate user
### POST /admin/users/<id>/delete — Delete user
### GET /admin/foods?page=1&q=search — List food items (paginated)
### GET /admin/foods/add — Add food form
### POST /admin/foods/add — Save new food
### GET /admin/foods/<id>/edit — Edit food form
### POST /admin/foods/<id>/edit — Save edited food
### POST /admin/foods/<id>/delete — Delete food
