from flask import Blueprint, request, jsonify, session
from flask_mail import Message
import pandas as pd
from .models import db, User, House, Prediction

prediction_bp = Blueprint("prediction", __name__)

# Model + stats injected from app.py via init
_model = None
_stats = None
_mail  = None

def init_prediction(model, stats, mail):
    global _model, _stats, _mail
    _model = model
    _stats = stats
    _mail  = mail

def _send_email(to, subject, body):
    try:
        msg = Message(subject, recipients=[to], html=body)
        _mail.send(msg)
    except Exception as e:
        print(f"Email error: {e}")

def validate_input(data):
    errors = []
    try:
        area = float(data.get("area_sqft", 0))
        if area < 100 or area > 50000:
            errors.append("Area 100 se 50,000 sq ft ke beech honi chahiye")
    except:
        errors.append("Area valid number hona chahiye")
    try:
        beds = int(data.get("bedrooms", 0))
        if beds < 1 or beds > 10:
            errors.append("Bedrooms 1 se 10 ke beech hone chahiye")
    except:
        errors.append("Bedrooms valid number hona chahiye")
    try:
        baths = int(data.get("bathrooms", 0))
        if baths < 1 or baths > 8:
            errors.append("Bathrooms 1 se 8 ke beech hone chahiye")
    except:
        errors.append("Bathrooms valid number hona chahiye")
    try:
        age = int(data.get("age_years", -1))
        if age < 0 or age > 100:
            errors.append("Property age 0 se 100 saal ke beech honi chahiye")
    except:
        errors.append("Age valid number hona chahiye")
    if data.get("city") not in _stats["cities"]:
        errors.append("Valid city select karo")
    return errors

@prediction_bp.route("/predict", methods=["POST"])
def predict():
    if "user_id" not in session:
        return jsonify({"success": False, "error": "Login karo pehle", "redirect": "/login"}), 401
    try:
        data   = request.get_json(force=True)
        errors = validate_input(data)
        if errors:
            return jsonify({"success": False, "error": " | ".join(errors)}), 400

        CAT_FEATURES = _stats["cat_features"]
        NUM_FEATURES = _stats["num_features"]
        ALL_FEATURES = CAT_FEATURES + NUM_FEATURES

        row = {f: data[f] for f in ALL_FEATURES}
        for f in NUM_FEATURES:
            row[f] = float(row[f])
        df_row = pd.DataFrame([row])[ALL_FEATURES]
        pred   = float(_model.predict(df_row)[0])
        low    = max(0, pred - _stats["mae"])
        high   = pred + _stats["mae"]
        crore  = pred / 100
        sqft   = round((pred * 100000) / float(data.get("area_sqft", 1000)), 0)

        house = House(
            city=data["city"], property_type=data["property_type"],
            locality_type=data["locality_type"], furnishing=data["furnishing"],
            area_sqft=float(data["area_sqft"]), bedrooms=int(data["bedrooms"]),
            bathrooms=int(data["bathrooms"]), age_years=int(data["age_years"]),
            floor=int(data["floor"]), total_floors=int(data["total_floors"]),
            parking=int(data["parking"]), lift=int(data["lift"]),
            gym=int(data["gym"]), security=int(data["security"]),
            power_backup=int(data["power_backup"]),
            vastu_compliant=int(data["vastu_compliant"]),
        )
        db.session.add(house)
        db.session.flush()

        prediction = Prediction(
            user_id=session["user_id"],
            house_id=house.house_id,
            predicted_price=round(pred, 2),
            price_crore=round(crore, 3),
        )
        db.session.add(prediction)
        db.session.commit()

        user = db.session.get(User, session["user_id"])
        _send_email(user.email, "GharMol - Aapki Property Price Predict Ho Gayi! 🏠", f"""
        <div style="font-family:Arial;max-width:500px;margin:auto;padding:20px;background:#fff8f0;border-radius:12px;">
          <h2 style="color:#FF6700;">🏡 GharMol Price Prediction</h2>
          <p>Namaste <b>{user.name}</b>!</p>
          <table style="width:100%;border-collapse:collapse;margin:10px 0;">
            <tr style="background:#FF6700;color:#fff;"><td style="padding:8px;">City</td><td style="padding:8px;">{data['city']}</td></tr>
            <tr style="background:#fff3e0;"><td style="padding:8px;">Property Type</td><td style="padding:8px;">{data['property_type']}</td></tr>
            <tr style="background:#FF6700;color:#fff;"><td style="padding:8px;">Area</td><td style="padding:8px;">{data['area_sqft']} sqft</td></tr>
            <tr style="background:#fff3e0;"><td style="padding:8px;">Bedrooms</td><td style="padding:8px;">{data['bedrooms']} BHK</td></tr>
            <tr style="background:#FF6700;color:#fff;"><td style="padding:8px;font-size:1.1rem;"><b>Predicted Price</b></td><td style="padding:8px;font-size:1.1rem;"><b>Rs.{round(pred,2)} Lakhs</b></td></tr>
            <tr style="background:#fff3e0;"><td style="padding:8px;">In Crore</td><td style="padding:8px;">Rs.{round(crore,3)} Cr</td></tr>
          </table>
          <p style="color:#888;font-size:.9rem;">— GharMol Team</p>
        </div>""")

        return jsonify({
            "success": True,
            "price_lakhs": round(pred, 2),
            "price_crore": round(crore, 3),
            "low":  round(low, 2),
            "high": round(high, 2),
            "r2":   _stats["r2"],
            "price_per_sqft": sqft,
            "prediction_id": prediction.prediction_id,
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "error": str(e)}), 400

@prediction_bp.route("/my-predictions")
def my_predictions():
    if "user_id" not in session:
        return jsonify({"success": False, "error": "Login karo"}), 401
    preds = Prediction.query.filter_by(user_id=session["user_id"])\
                .order_by(Prediction.date.desc()).limit(50).all()
    result = []
    for p in preds:
        h = p.house
        result.append({
            "prediction_id":  p.prediction_id,
            "city":           h.city,
            "property_type":  h.property_type,
            "area_sqft":      h.area_sqft,
            "bedrooms":       h.bedrooms,
            "locality_type":  h.locality_type,
            "furnishing":     h.furnishing,
            "predicted_price": p.predicted_price,
            "price_crore":    p.price_crore,
            "date":           p.date.strftime("%d %b %Y, %I:%M %p"),
        })
    return jsonify({"success": True, "predictions": result, "user_name": session.get("user_name")})

@prediction_bp.route("/stats")
def model_stats():
    return jsonify(_stats)
