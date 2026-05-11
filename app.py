from flask import Flask, request, jsonify, render_template, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail, Message
from werkzeug.security import generate_password_hash, check_password_hash
from itsdangerous import URLSafeTimedSerializer
import joblib, json, pandas as pd, os
from datetime import datetime

app = Flask(__name__, template_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates'))
app.secret_key = "gharmol_customer_2024"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///gharmol.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# ── EMAIL CONFIG ──────────────────────────────────────────────────────────────
app.config["MAIL_SERVER"]   = "smtp.gmail.com"
app.config["MAIL_PORT"]     = 587
app.config["MAIL_USE_TLS"]  = True
app.config["MAIL_USERNAME"] = "gharmolapp@gmail.com"
app.config["MAIL_PASSWORD"] = "your_app_password"
app.config["MAIL_DEFAULT_SENDER"] = ("GharMol", "gharmolapp@gmail.com")

db   = SQLAlchemy(app)
mail = Mail(app)
s    = URLSafeTimedSerializer(app.secret_key)

BASE  = os.path.dirname(os.path.abspath(__file__))
model = joblib.load(os.path.join(BASE, "india_model.pkl"))
with open(os.path.join(BASE, "india_model_stats.json"), encoding="utf-8") as f:
    stats = json.load(f)

CAT_FEATURES = stats["cat_features"]
NUM_FEATURES = stats["num_features"]
ALL_FEATURES = CAT_FEATURES + NUM_FEATURES

# ── MODELS ────────────────────────────────────────────────────────────────────

class User(db.Model):
    __tablename__ = "user"
    user_id    = db.Column(db.Integer, primary_key=True)
    name       = db.Column(db.String(100), nullable=False)
    email      = db.Column(db.String(120), unique=True, nullable=False)
    password   = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    predictions= db.relationship("Prediction", backref="user", lazy=True)

class House(db.Model):
    __tablename__   = "house"
    house_id        = db.Column(db.Integer, primary_key=True)
    city            = db.Column(db.String(50))
    property_type   = db.Column(db.String(50))
    locality_type   = db.Column(db.String(20))
    furnishing      = db.Column(db.String(30))
    area_sqft       = db.Column(db.Float)
    bedrooms        = db.Column(db.Integer)
    bathrooms       = db.Column(db.Integer)
    age_years       = db.Column(db.Integer)
    floor           = db.Column(db.Integer)
    total_floors    = db.Column(db.Integer)
    parking         = db.Column(db.Integer)
    lift            = db.Column(db.Integer)
    gym             = db.Column(db.Integer)
    security        = db.Column(db.Integer)
    power_backup    = db.Column(db.Integer)
    vastu_compliant = db.Column(db.Integer)
    predictions     = db.relationship("Prediction", backref="house", lazy=True)

class Prediction(db.Model):
    __tablename__   = "prediction"
    prediction_id   = db.Column(db.Integer, primary_key=True)
    user_id         = db.Column(db.Integer, db.ForeignKey("user.user_id"), nullable=False)
    house_id        = db.Column(db.Integer, db.ForeignKey("house.house_id"), nullable=False)
    predicted_price = db.Column(db.Float)
    price_crore     = db.Column(db.Float)
    date            = db.Column(db.DateTime, default=datetime.utcnow)

with app.app_context():
    db.create_all()

# ── VALIDATION ────────────────────────────────────────────────────────────────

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
    if data.get("city") not in stats["cities"]:
        errors.append("Valid city select karo")
    return errors

def send_email(to, subject, body):
    try:
        msg = Message(subject, recipients=[to], html=body)
        mail.send(msg)
    except Exception as e:
        print(f"Email error: {e}")

# ── ROUTES ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    user = None
    if "user_id" in session:
        user = db.session.get(User, session["user_id"])
    return render_template("index.html", stats=stats, user=user)

@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("index"))
    if request.method == "POST":
        data  = request.get_json(force=True)
        email = data.get("email", "").strip().lower()
        pwd   = data.get("password", "")
        if not email or not pwd:
            return jsonify({"success": False, "error": "Email aur password dono bharein"})
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, pwd):
            session["user_id"]   = user.user_id
            session["user_name"] = user.name
            return jsonify({"success": True, "redirect": "/"})
        return jsonify({"success": False, "error": "Email ya password galat hai"})
    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("index"))
    if request.method == "POST":
        data  = request.get_json(force=True)
        name  = data.get("name", "").strip()
        email = data.get("email", "").strip().lower()
        pwd   = data.get("password", "")
        if not name or not email or not pwd:
            return jsonify({"success": False, "error": "Saare fields bharein"})
        if len(pwd) < 6:
            return jsonify({"success": False, "error": "Password kam se kam 6 characters ka hona chahiye"})
        if User.query.filter_by(email=email).first():
            return jsonify({"success": False, "error": "Yeh email already registered hai"})
        user = User(name=name, email=email, password=generate_password_hash(pwd))
        db.session.add(user)
        db.session.commit()
        session["user_id"]   = user.user_id
        session["user_name"] = user.name
        # Welcome Email
        send_email(email, "GharMol mein Aapka Swagat Hai! 🏡", f"""
        <div style="font-family:Arial;max-width:500px;margin:auto;padding:20px;background:#fff8f0;border-radius:12px;">
          <h2 style="color:#FF6700;">🏡 GharMol</h2>
          <p>Namaste <b>{name}</b>!</p>
          <p>Aapka GharMol mein swagat hai. Ab aap 15 major Indian cities mein ghar ki sahi keemat jaan sakte hain.</p>
          <p style="color:#888;font-size:.9rem;">— GharMol Team</p>
        </div>""")
        return jsonify({"success": True, "redirect": "/"})
    return render_template("register.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

# ── PROFILE ───────────────────────────────────────────────────────────────────

@app.route("/profile", methods=["GET"])
def profile():
    if "user_id" not in session:
        return jsonify({"success": False, "error": "Login karo"}), 401
    user = db.session.get(User, session["user_id"])
    if not user:
        session.clear()
        return jsonify({"success": False, "error": "User nahi mila"}), 404
    pred_count = Prediction.query.filter_by(user_id=user.user_id).count()
    return jsonify({
        "success":    True,
        "name":       user.name,
        "email":      user.email,
        "joined":     user.created_at.strftime("%d %b %Y") if user.created_at else "?",
        "pred_count": pred_count,
    })

@app.route("/profile/update-name", methods=["POST"])
def update_name():
    if "user_id" not in session:
        return jsonify({"success": False, "error": "Login karo"}), 401
    data = request.get_json(force=True)
    name = data.get("name", "").strip()
    if not name or len(name) < 2:
        return jsonify({"success": False, "error": "Valid naam daalo (kam se kam 2 characters)"})
    user = db.session.get(User, session["user_id"])
    user.name = name
    db.session.commit()
    session["user_name"] = name
    return jsonify({"success": True, "message": "Naam update ho gaya!"})

@app.route("/profile/update-password", methods=["POST"])
def update_password():
    if "user_id" not in session:
        return jsonify({"success": False, "error": "Login karo"}), 401
    data     = request.get_json(force=True)
    old_pwd  = data.get("old_password", "")
    new_pwd  = data.get("new_password", "")
    if not old_pwd or not new_pwd:
        return jsonify({"success": False, "error": "Saare fields bharein"})
    if len(new_pwd) < 6:
        return jsonify({"success": False, "error": "Naya password kam se kam 6 characters ka hona chahiye"})
    user = db.session.get(User, session["user_id"])
    if not check_password_hash(user.password, old_pwd):
        return jsonify({"success": False, "error": "Purana password galat hai"})
    user.password = generate_password_hash(new_pwd)
    db.session.commit()
    return jsonify({"success": True, "message": "Password change ho gaya!"})

@app.route("/profile/delete", methods=["DELETE"])
def delete_account():
    if "user_id" not in session:
        return jsonify({"success": False, "error": "Login karo"}), 401
    user = db.session.get(User, session["user_id"])
    if not user:
        return jsonify({"success": False, "error": "User nahi mila"}), 404
    Prediction.query.filter_by(user_id=user.user_id).delete()
    db.session.delete(user)
    db.session.commit()
    session.clear()
    return jsonify({"success": True, "message": "Account delete ho gaya"})

# ── FORGOT PASSWORD ───────────────────────────────────────────────────────────

@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        data  = request.get_json(force=True)
        email = data.get("email", "").strip().lower()
        user  = User.query.filter_by(email=email).first()
        if not user:
            return jsonify({"success": False, "error": "Yeh email registered nahi hai"})
        token = s.dumps(email, salt="password-reset")
        link  = url_for("reset_password", token=token, _external=True)
        send_email(email, "GharMol - Password Reset Link 🔑", f"""
        <div style="font-family:Arial;max-width:500px;margin:auto;padding:20px;background:#fff8f0;border-radius:12px;">
          <h2 style="color:#FF6700;">🏡 GharMol</h2>
          <p>Namaste <b>{user.name}</b>!</p>
          <p>Password reset karne ke liye neeche click karo:</p>
          <a href="{link}" style="display:inline-block;padding:10px 20px;background:#FF6700;color:#fff;border-radius:8px;text-decoration:none;margin:10px 0;">Password Reset Karo</a>
          <p style="color:#888;font-size:.85rem;">Yeh link 30 minute mein expire ho jayega.</p>
          <p style="color:#888;font-size:.9rem;">— GharMol Team</p>
        </div>""")
        return jsonify({"success": True, "message": "Reset link aapke email pe bhej diya gaya!"})
    return render_template("forgot_password.html")

@app.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    try:
        email = s.loads(token, salt="password-reset", max_age=1800)
    except:
        return render_template("reset_password.html", error="Link expire ho gaya ya invalid hai", token=token)
    if request.method == "POST":
        data    = request.get_json(force=True)
        new_pwd = data.get("password", "")
        if len(new_pwd) < 6:
            return jsonify({"success": False, "error": "Password kam se kam 6 characters ka hona chahiye"})
        user = User.query.filter_by(email=email).first()
        if not user:
            return jsonify({"success": False, "error": "User nahi mila"})
        user.password = generate_password_hash(new_pwd)
        db.session.commit()
        return jsonify({"success": True, "message": "Password reset ho gaya! Ab login karo.", "redirect": "/login"})
    return render_template("reset_password.html", token=token, error=None)

# ── PREDICT ───────────────────────────────────────────────────────────────────

@app.route("/predict", methods=["POST"])
def predict():
    if "user_id" not in session:
        return jsonify({"success": False, "error": "Login karo pehle", "redirect": "/login"}), 401
    try:
        data   = request.get_json(force=True)
        errors = validate_input(data)
        if errors:
            return jsonify({"success": False, "error": " | ".join(errors)}), 400
        row = {f: data[f] for f in ALL_FEATURES}
        for f in NUM_FEATURES:
            row[f] = float(row[f])
        df_row = pd.DataFrame([row])[ALL_FEATURES]
        pred   = float(model.predict(df_row)[0])
        low    = max(0, pred - stats["mae"])
        high   = pred + stats["mae"]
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

        # Prediction Email
        user = db.session.get(User, session["user_id"])
        send_email(user.email, "GharMol - Aapki Property Price Predict Ho Gayi! 🏠", f"""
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
            "r2":   stats["r2"],
            "price_per_sqft": sqft,
            "prediction_id": prediction.prediction_id,
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "error": str(e)}), 400

@app.route("/my-predictions")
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
            "predicted_price":p.predicted_price,
            "price_crore":    p.price_crore,
            "date":           p.date.strftime("%d %b %Y, %I:%M %p"),
        })
    return jsonify({"success": True, "predictions": result, "user_name": session.get("user_name")})

@app.route("/stats")
def model_stats():
    return jsonify(stats)

if __name__ == "__main__":
    app.run(debug=True, port=5001)
