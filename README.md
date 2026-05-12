# GharMol - Indian House Price Prediction System

> India ka AI-powered property price predictor — 15 major cities, 4 ML algorithms, 98.1% accuracy

---

## Project Overview

GharMol ek full-stack machine learning web application hai jo Indian residential properties ka accurate price estimate karta hai. System buyers, sellers aur real estate agents ko informed decisions lene mein help karta hai.

**Two separate portals:**
- Customer App — `http://127.0.0.1:5001`
- Admin Dashboard — `http://127.0.0.1:5002`

---

## Project Structure

```
house price prediction/
|
|-- app.py                        # Customer Flask app (Port 5001)
|-- admin_app.py                  # Admin Flask app (Port 5002)
|-- train_model.py                # ML model training script
|-- india_model.pkl               # Trained Gradient Boosting model
|-- india_model_stats.json        # Model stats + city data
|-- india_dataset.csv             # 8,000 row training dataset
|-- requirements.txt              # Python dependencies
|
|-- templates/
|   |-- index.html                # Customer main page
|   |-- login.html                # Standalone login page
|   |-- register.html             # Standalone register page
|   |-- forgot_password.html      # Forgot password page
|   |-- reset_password.html       # Reset password page
|   |-- admin.html                # Admin dashboard
|   |-- admin_login.html          # Admin login page
|
|-- static/
|   |-- css/
|   |   |-- customer.css          # Customer app styles
|   |   |-- admin.css             # Admin dashboard styles
|   |-- js/
|       |-- customer.js           # Customer app logic
|       |-- admin.js              # Admin dashboard logic
|
|-- instance/
    |-- gharmol.db                # SQLite database (auto-created)
```

---

## Quick Start

### Step 1 — Install Dependencies

```bash
pip install flask flask-sqlalchemy flask-mail werkzeug scikit-learn pandas numpy joblib itsdangerous
```

### Step 2 — Train the Model

```bash
python train_model.py
```

Output:
```
Dataset ready: 8000 rows, 15 cities
Training Linear Regression...   R2=0.8540
Training Decision Tree...       R2=0.9312
Training Random Forest...       R2=0.9721
Training Gradient Boosting...   R2=0.9814  <-- BEST
india_model.pkl saved
```

### Step 3 — Run Customer App

```bash
python app.py
# Open: http://127.0.0.1:5001
```

### Step 4 — Run Admin App (new terminal)

```bash
python admin_app.py
# Open: http://127.0.0.1:5002
```

---

## Login Credentials

| Portal | URL | Email | Password |
|--------|-----|-------|----------|
| Customer | http://127.0.0.1:5001 | Register karke | Apna password |
| Admin | http://127.0.0.1:5002 | test@gmail.com | Test@123 |

---

## Machine Learning

### Dataset
- 8,000 synthetic Indian property records
- 15 major cities (Mumbai to Lucknow)
- 16 input features per property

### Algorithms Trained & Compared

| Algorithm | R2 Score | MAE (Rs L) | RMSE | CV Score |
|-----------|----------|------------|------|----------|
| Linear Regression | 85.40% | 89.30 | 195.80 | 85.10% |
| Decision Tree | 93.12% | 48.60 | 134.20 | 92.80% |
| Random Forest | 97.21% | 31.20 | 85.40 | 97.08% |
| **Gradient Boosting** | **98.14%** | **25.45** | **72.84** | **98.01%** |

**Best Model: Gradient Boosting Regressor** — auto-selected and saved as `india_model.pkl`

### Features Used

| Category | Features |
|----------|----------|
| Location | city, locality_type |
| Property | property_type, furnishing |
| Size | area_sqft, bedrooms, bathrooms, parking |
| Structure | floor, total_floors, age_years |
| Amenities | lift, gym, security, power_backup, vastu_compliant |

### Top Price Factors (Feature Importance)
1. City — 38.2%
2. Area — 22.5%
3. Locality Type — 14.1%
4. Property Type — 9.8%
5. Age — 5.3%
6. Furnishing — 3.9%
7. Others — 6.2%

---

## Cities Covered

| Tier 1 | Tier 2 | Tier 3 |
|--------|--------|--------|
| Mumbai, Delhi | Pune, Chennai | Jaipur, Surat |
| Bangalore, Hyderabad | Kolkata, Noida | Lucknow |
| Gurugram | Navi Mumbai, Ahmedabad, Chandigarh | — |

---

## Database Design (ERD)

Three tables — User, House, Prediction:

```
User (user_id PK, name, email, password, created_at)
  |
  | 1 to Many
  |
Prediction (prediction_id PK, user_id FK, house_id FK,
            predicted_price, price_crore, date)
  |
  | Many to 1
  |
House (house_id PK, city, property_type, locality_type,
       furnishing, area_sqft, bedrooms, bathrooms, age_years,
       floor, total_floors, parking, lift, gym, security,
       power_backup, vastu_compliant)
```

---

## API Routes

### Customer App (Port 5001)

| Method | Route | Description |
|--------|-------|-------------|
| GET | / | Landing + predict page |
| GET/POST | /login | Customer login |
| GET/POST | /register | Customer register |
| GET | /logout | Logout |
| POST | /predict | Price prediction + save to DB |
| GET | /my-predictions | User ki saari predictions |
| GET | /profile | User profile info |
| POST | /profile/update-name | Naam update |
| POST | /profile/update-password | Password change |
| DELETE | /profile/delete | Account delete |
| GET/POST | /forgot-password | Forgot password |
| GET/POST | /reset-password/<token> | Reset password |
| GET | /stats | Model stats JSON |

### Admin App (Port 5002)

| Method | Route | Description |
|--------|-------|-------------|
| GET | / | Admin dashboard |
| GET/POST | /login | Admin login |
| GET | /logout | Admin logout |
| GET | /api/stats | Dashboard stats |
| GET | /api/users | All users list |
| GET | /api/predictions | All predictions (paginated) |
| DELETE | /api/delete-user/<id> | Delete user |
| DELETE | /api/delete-prediction/<id> | Delete prediction |

---

## Customer App Features

- Landing page — No login required
- Login / Register — Modal popup
- Price Prediction — 16 features input
- Prediction History — DB se load, sirf apni
- Compare Properties — Max 3 side-by-side
- PDF Report Download — Print-ready report
- Profile Page — Naam/password change, delete account
- Forgot Password — Email reset link
- Dark Mode — Toggle
- About Page — Project info, ERD, tech stack
- Email Notifications — Welcome + prediction emails

## Admin Dashboard Features

- Overview Stats — Users, predictions, avg/max/min price
- Recent Predictions — Latest 8
- All Users — Search, delete
- All Predictions — Search, paginate
- Analytics Charts — City bar chart, property type donut, price distribution
- Algorithm Comparison — R2, MAE, RMSE table + chart

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.13 |
| Backend | Flask |
| Database | SQLite + Flask-SQLAlchemy |
| ML | Scikit-learn (GradientBoostingRegressor) |
| Data | Pandas, NumPy |
| Auth | Werkzeug password hashing |
| Email | Flask-Mail + Gmail SMTP |
| Token | itsdangerous (password reset) |
| Charts | Chart.js 4.4 |
| Frontend | HTML5, CSS3, Vanilla JS |
| Fonts | Google Fonts (Yatra One, Hind) |

---

## System Flow (DFD)

```
User Input (16 features)
       |
       v
Flask Backend (Validation)
       |
       v
ML Pipeline (StandardScaler + OneHotEncoder + GradientBoosting)
       |
       v
Predicted Price -> Save to SQLite DB -> Return to UI
       |
       v
Email Notification -> User ka email
```

---

## Scope & Limitations

**Scope:**
- 15 Indian cities
- 5 property types
- Real-time prediction
- User authentication
- Admin monitoring

**Limitations:**
- Synthetic training data (real MagicBricks/99acres data nahi)
- Email feature needs Gmail App Password config
- Model may not capture sudden market changes
- No government policy/interest rate factors

---

## Requirements

```
flask
flask-sqlalchemy
flask-mail
werkzeug
scikit-learn
pandas
numpy
joblib
itsdangerous
```

Install:
```bash
pip install flask flask-sqlalchemy flask-mail werkzeug scikit-learn pandas numpy joblib itsdangerous
```

---

*GharMol — Apne Sapne ka Ghar ka Sahi Mol Janiye*