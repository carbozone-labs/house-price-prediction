from flask import Flask, request, jsonify, render_template, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
import os
from datetime import datetime

app = Flask(__name__, template_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates'))
app.secret_key = "gharmol_admin_2024"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///gharmol.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

ADMIN_EMAIL    = "test@gmail.com"
ADMIN_PASSWORD = "Test@123"

class User(db.Model):
    __tablename__ = "user"
    user_id    = db.Column(db.Integer, primary_key=True)
    name       = db.Column(db.String(100))
    email      = db.Column(db.String(120))
    password   = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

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

def is_admin():
    return session.get("is_admin") == True

@app.route("/")
def index():
    if not is_admin():
        return redirect(url_for("admin_login"))
    return render_template("admin.html")

@app.route("/login", methods=["GET", "POST"])
def admin_login():
    if is_admin():
        return redirect(url_for("index"))
    if request.method == "POST":
        data  = request.get_json(force=True)
        email = data.get("email", "").strip().lower()
        pwd   = data.get("password", "")
        if not email or not pwd:
            return jsonify({"success": False, "error": "Email aur password dono bharein"})
        if email == ADMIN_EMAIL.lower() and pwd == ADMIN_PASSWORD:
            session["is_admin"]  = True
            session["user_name"] = "Admin"
            return jsonify({"success": True, "redirect": "/"})
        return jsonify({"success": False, "error": "Galat credentials! Sirf admin access kar sakta hai."})
    return render_template("admin_login.html")

@app.route("/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))

@app.route("/api/stats")
def admin_stats():
    if not is_admin():
        return jsonify({"error": "Unauthorized"}), 403
    total_users       = User.query.count()
    total_predictions = Prediction.query.count()
    total_houses      = House.query.count()
    avg_price = db.session.query(db.func.avg(Prediction.predicted_price)).scalar() or 0
    max_price = db.session.query(db.func.max(Prediction.predicted_price)).scalar() or 0
    min_price = db.session.query(db.func.min(Prediction.predicted_price)).scalar() or 0
    from sqlalchemy import func
    city_counts = db.session.query(House.city, func.count(Prediction.prediction_id))\
        .join(Prediction, House.house_id == Prediction.house_id)\
        .group_by(House.city).order_by(func.count(Prediction.prediction_id).desc()).all()
    type_counts = db.session.query(House.property_type, func.count(Prediction.prediction_id))\
        .join(Prediction, House.house_id == Prediction.house_id)\
        .group_by(House.property_type).all()
    recent = Prediction.query.order_by(Prediction.date.desc()).limit(8).all()
    recent_list = []
    for p in recent:
        u = User.query.get(p.user_id)
        h = p.house
        recent_list.append({
            "id":    p.prediction_id,
            "user":  u.name  if u else "Unknown",
            "email": u.email if u else "?",
            "city":  h.city  if h else "?",
            "type":  h.property_type if h else "?",
            "area":  h.area_sqft if h else 0,
            "beds":  h.bedrooms  if h else 0,
            "price": p.predicted_price,
            "date":  p.date.strftime("%d %b %Y, %I:%M %p"),
        })
    return jsonify({
        "total_users": total_users,
        "total_predictions": total_predictions,
        "total_houses": total_houses,
        "avg_price": round(avg_price, 2),
        "max_price": round(max_price, 2),
        "min_price": round(min_price, 2),
        "city_counts": [{"city": c, "count": n} for c, n in city_counts],
        "type_counts": [{"type": t, "count": n} for t, n in type_counts],
        "recent": recent_list,
    })

@app.route("/api/users")
def admin_users():
    if not is_admin():
        return jsonify({"error": "Unauthorized"}), 403
    users = User.query.order_by(User.created_at.desc()).all()
    result = []
    for u in users:
        pred_count = Prediction.query.filter_by(user_id=u.user_id).count()
        last_pred  = Prediction.query.filter_by(user_id=u.user_id)\
                        .order_by(Prediction.date.desc()).first()
        result.append({
            "user_id":    u.user_id,
            "name":       u.name,
            "email":      u.email,
            "pred_count": pred_count,
            "joined":     u.created_at.strftime("%d %b %Y") if u.created_at else "?",
            "last_active":last_pred.date.strftime("%d %b %Y") if last_pred else "No activity",
        })
    return jsonify({"users": result})

@app.route("/api/predictions")
def admin_predictions():
    if not is_admin():
        return jsonify({"error": "Unauthorized"}), 403
    page     = request.args.get("page", 1, type=int)
    per_page = 15
    preds    = Prediction.query.order_by(Prediction.date.desc())\
                .paginate(page=page, per_page=per_page, error_out=False)
    result = []
    for p in preds.items:
        u = User.query.get(p.user_id)
        h = p.house
        result.append({
            "prediction_id": p.prediction_id,
            "user":       u.name  if u else "?",
            "email":      u.email if u else "?",
            "city":       h.city  if h else "?",
            "type":       h.property_type if h else "?",
            "area":       h.area_sqft if h else 0,
            "beds":       h.bedrooms  if h else 0,
            "locality":   h.locality_type if h else "?",
            "furnishing": h.furnishing if h else "?",
            "price":      p.predicted_price,
            "crore":      p.price_crore,
            "date":       p.date.strftime("%d %b %Y, %I:%M %p"),
        })
    return jsonify({
        "predictions": result,
        "total":   preds.total,
        "pages":   preds.pages,
        "current": page,
    })

@app.route("/api/user-predictions/<int:uid>")
def user_predictions(uid):
    if not is_admin():
        return jsonify({"error": "Unauthorized"}), 403
    user  = User.query.get(uid)
    preds = Prediction.query.filter_by(user_id=uid)\
                .order_by(Prediction.date.desc()).all()
    result = []
    for p in preds:
        h = p.house
        result.append({
            "prediction_id": p.prediction_id,
            "city":       h.city if h else "?",
            "type":       h.property_type if h else "?",
            "area":       h.area_sqft if h else 0,
            "beds":       h.bedrooms  if h else 0,
            "locality":   h.locality_type if h else "?",
            "furnishing": h.furnishing if h else "?",
            "price":      p.predicted_price,
            "crore":      p.price_crore,
            "date":       p.date.strftime("%d %b %Y, %I:%M %p"),
        })
    return jsonify({
        "user_name": user.name if user else "?",
        "user_email": user.email if user else "?",
        "predictions": result
    })

@app.route("/api/delete-user/<int:uid>", methods=["DELETE"])
def admin_delete_user(uid):
    if not is_admin():
        return jsonify({"error": "Unauthorized"}), 403
    user = User.query.get(uid)
    if not user:
        return jsonify({"error": "User not found"}), 404
    Prediction.query.filter_by(user_id=uid).delete()
    db.session.delete(user)
    db.session.commit()
    return jsonify({"success": True})

@app.route("/api/delete-prediction/<int:pid>", methods=["DELETE"])
def admin_delete_prediction(pid):
    if not is_admin():
        return jsonify({"error": "Unauthorized"}), 403
    p = Prediction.query.get(pid)
    if not p:
        return jsonify({"error": "Not found"}), 404
    db.session.delete(p)
    db.session.commit()
    return jsonify({"success": True})

if __name__ == "__main__":
    app.run(debug=True, port=5002)