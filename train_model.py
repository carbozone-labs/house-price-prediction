"""
🇮🇳 Indian Cities House Price Prediction — Model Training Script
Realistic synthetic data for 15 major Indian cities.
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
import joblib, json, os

np.random.seed(42)

# ── City configurations (realistic Indian market prices in ₹ Lakhs) ───────────
CITIES = {
    "Mumbai":        {"base": 180, "premium": 1.9, "tier": 1},
    "Delhi":         {"base": 140, "premium": 1.7, "tier": 1},
    "Bangalore":     {"base": 120, "premium": 1.6, "tier": 1},
    "Pune":          {"base": 85,  "premium": 1.4, "tier": 2},
    "Hyderabad":     {"base": 95,  "premium": 1.5, "tier": 1},
    "Chennai":       {"base": 90,  "premium": 1.45,"tier": 2},
    "Kolkata":       {"base": 70,  "premium": 1.3, "tier": 2},
    "Ahmedabad":     {"base": 65,  "premium": 1.25,"tier": 2},
    "Jaipur":        {"base": 55,  "premium": 1.2, "tier": 3},
    "Surat":         {"base": 50,  "premium": 1.15,"tier": 3},
    "Lucknow":       {"base": 45,  "premium": 1.1, "tier": 3},
    "Noida":         {"base": 100, "premium": 1.5, "tier": 2},
    "Gurugram":      {"base": 130, "premium": 1.65,"tier": 1},
    "Navi Mumbai":   {"base": 110, "premium": 1.55,"tier": 2},
    "Chandigarh":    {"base": 75,  "premium": 1.35,"tier": 2},
}

PROPERTY_TYPES = ["Apartment", "Villa", "Independent House", "Penthouse", "Studio"]
FURNISHING     = ["Unfurnished", "Semi-Furnished", "Fully Furnished"]
LOCALITIES     = ["Prime", "Mid", "Outskirts"]

N = 8000
rows = []

for _ in range(N):
    city      = np.random.choice(list(CITIES.keys()))
    cfg       = CITIES[city]
    prop_type = np.random.choice(PROPERTY_TYPES, p=[0.45, 0.15, 0.25, 0.05, 0.10])
    furnish   = np.random.choice(FURNISHING)
    locality  = np.random.choice(LOCALITIES, p=[0.25, 0.50, 0.25])

    # Base area by property type (sq ft)
    area_ranges = {
        "Apartment":         (400, 2200),
        "Villa":             (1800, 6000),
        "Independent House": (900, 4000),
        "Penthouse":         (2000, 8000),
        "Studio":            (250, 600),
    }
    lo, hi = area_ranges[prop_type]
    area = np.random.randint(lo, hi)

    bedrooms   = np.random.choice([1,2,3,4,5], p=[0.10,0.30,0.35,0.18,0.07])
    bathrooms  = np.clip(bedrooms + np.random.randint(-1, 2), 1, 6)
    age        = np.random.randint(0, 40)
    floor      = np.random.randint(0, 30)
    total_floors = max(floor, np.random.randint(floor, floor+20))
    parking    = np.random.randint(0, 3)
    lift       = 1 if total_floors > 3 else np.random.randint(0, 2)
    gym        = np.random.randint(0, 2)
    security   = np.random.randint(0, 2)
    power_backup = np.random.randint(0, 2)
    vastu      = np.random.randint(0, 2)

    # Locality multiplier
    loc_mult = {"Prime": 1.4, "Mid": 1.0, "Outskirts": 0.7}[locality]

    # Furnish multiplier
    fur_mult = {"Unfurnished": 1.0, "Semi-Furnished": 1.08, "Fully Furnished": 1.18}[furnish]

    # Property type multiplier
    type_mult = {
        "Apartment": 1.0, "Villa": 1.5, "Independent House": 1.2,
        "Penthouse": 2.0, "Studio": 0.85
    }[prop_type]

    # Price in ₹ Lakhs
    price = (
        cfg["base"] * (area / 1000) * cfg["premium"]
        * loc_mult * fur_mult * type_mult
        + bedrooms  * 2.5
        + bathrooms * 1.5
        - age       * 0.8
        + floor     * 0.3
        + parking   * 3
        + lift      * 2
        + gym       * 4
        + security  * 2
        + power_backup * 1.5
        + vastu     * 1.5
        + np.random.normal(0, cfg["base"] * 0.08)
    )
    price = round(max(10, price), 2)

    rows.append({
        "city": city, "property_type": prop_type, "locality_type": locality,
        "furnishing": furnish, "area_sqft": area, "bedrooms": bedrooms,
        "bathrooms": bathrooms, "age_years": age, "floor": floor,
        "total_floors": total_floors, "parking": parking, "lift": lift,
        "gym": gym, "security": security, "power_backup": power_backup,
        "vastu_compliant": vastu, "price_lakhs": price,
    })

df = pd.DataFrame(rows)
df.to_csv("india_dataset.csv", index=False)
print(f"✅ Dataset: {len(df)} rows across {len(CITIES)} cities")
print(df.groupby("city")["price_lakhs"].mean().round(1).sort_values(ascending=False))

# ── Features ────────────────────────────────────────────────────────────────
CAT_FEATURES = ["city", "property_type", "locality_type", "furnishing"]
NUM_FEATURES = ["area_sqft","bedrooms","bathrooms","age_years","floor",
                "total_floors","parking","lift","gym","security",
                "power_backup","vastu_compliant"]
ALL_FEATURES = CAT_FEATURES + NUM_FEATURES
TARGET       = "price_lakhs"

X = df[ALL_FEATURES]
y = df[TARGET]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# ── Pipeline ─────────────────────────────────────────────────────────────────
preprocessor = ColumnTransformer([
    ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CAT_FEATURES),
    ("num", StandardScaler(), NUM_FEATURES),
])

pipeline = Pipeline([
    ("prep",  preprocessor),
    ("model", GradientBoostingRegressor(
        n_estimators=400, max_depth=6, learning_rate=0.05,
        subsample=0.8, min_samples_leaf=5, random_state=42
    )),
])

print("\n⏳ Training model…")
pipeline.fit(X_train, y_train)

y_pred = pipeline.predict(X_test)
mae  = mean_absolute_error(y_test, y_pred)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
r2   = r2_score(y_test, y_pred)

print(f"\n📊 Model Performance")
print(f"   MAE  : ₹{mae:.2f} Lakhs")
print(f"   RMSE : ₹{rmse:.2f} Lakhs")
print(f"   R²   : {r2:.4f}")

# Feature importance (from inner model)
ohe_names = pipeline.named_steps["prep"].named_transformers_["cat"].get_feature_names_out(CAT_FEATURES)
feat_names = list(ohe_names) + NUM_FEATURES
importances = pipeline.named_steps["model"].feature_importances_

# Group importances back to original feature names
fi_grouped = {}
for cat in CAT_FEATURES:
    idx = [i for i, n in enumerate(feat_names) if n.startswith(cat + "_")]
    fi_grouped[cat] = float(np.sum(importances[idx]))
for num in NUM_FEATURES:
    idx = feat_names.index(num)
    fi_grouped[num] = float(importances[idx])

# City-wise stats
city_stats = df.groupby("city")["price_lakhs"].agg(["mean","min","max"]).round(2).to_dict()

stats = {
    "mae": round(mae, 2), "rmse": round(rmse, 2), "r2": round(r2, 4),
    "feature_importances": fi_grouped,
    "cities": list(CITIES.keys()),
    "city_stats": {
        c: {"mean": city_stats["mean"][c], "min": city_stats["min"][c], "max": city_stats["max"][c]}
        for c in CITIES
    },
    "property_types": PROPERTY_TYPES,
    "furnishing_options": FURNISHING,
    "locality_types": LOCALITIES,
    "price_min": round(float(y.min()), 2),
    "price_max": round(float(y.max()), 2),
    "price_mean": round(float(y.mean()), 2),
    "cat_features": CAT_FEATURES,
    "num_features": NUM_FEATURES,
}

joblib.dump(pipeline, "india_model.pkl")
with open("india_model_stats.json", "w") as f:
    json.dump(stats, f, indent=2, ensure_ascii=False)

print("\n✅ india_model.pkl saved")
print("✅ india_model_stats.json saved")
