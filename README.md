# 🏡 GharMol — Indian Cities House Price Predictor
### घर मोल — भारतीय शहरों में घर की कीमत का अनुमान

---

## 🇮🇳 Supported Cities (15 शहर)

| Tier 1 | Tier 2 | Tier 3 |
|---|---|---|
| Mumbai, Delhi, Bangalore | Pune, Chennai, Kolkata | Jaipur, Surat, Lucknow |
| Hyderabad, Gurugram | Ahmedabad, Noida, Navi Mumbai, Chandigarh | — |

---

## 📁 Files

```
india_house_app/
├── train_model.py         # ML training (run first)
├── app.py                 # Flask API (port 5001)
├── templates/index.html   # Frontend UI
├── india_model.pkl        # Trained model (auto-generated)
├── india_model_stats.json # Stats & city data (auto-generated)
├── india_dataset.csv      # 8000-row synthetic dataset (auto-generated)
└── requirements.txt
```

---

## 🚀 Quick Start

```bash
# 1. Dependencies install karo
pip install -r requirements.txt

# 2. Model train karo
python train_model.py

# 3. App chalao
python app.py
```

Then open **http://localhost:5001**

---

## 📊 Model Performance

| Metric | Value |
|---|---|
| Algorithm | Gradient Boosting + OneHotEncoder |
| R² Accuracy | **~98.1%** |
| MAE | ~₹25 Lakhs |
| Cities | 15 major Indian cities |
| Training Rows | 8,000 |

---

## 🎨 Features

- 🇮🇳 Tricolor design theme (saffron + white + green)
- 📍 15 cities with realistic price ranges
- 🏠 5 property types (Apartment, Villa, Independent House, Penthouse, Studio)
- ✨ Amenity toggles (Lift, Gym, Security, Power Backup, Vastu)
- 📐 Area, floor, age sliders
- 💰 Result in ₹ Lakhs + Crore conversion
- 🏙️ City average price comparison
- 📊 Feature importance chart
- 🎯 Animated price counter