from flask import Blueprint, request, jsonify, render_template, redirect, url_for, session
from sqlalchemy import func
from .models import db, User, House, Prediction

admin_bp = Blueprint("admin", __name__)

ADMIN_EMAIL    = "test@gmail.com"
ADMIN_PASSWORD = "Test@123"

def is_admin():
    return session.get("is_admin") == True

# ── ADMIN LOGIN / LOGOUT ──────────────────────────────────────────────────────

@admin_bp.route("/")
def index():
    if not is_admin():
        return redirect(url_for("admin.admin_login"))
    return render_template("admin.html")

@admin_bp.route("/login", methods=["GET", "POST"])
def admin_login():
    if is_admin():
        return redirect(url_for("admin.index"))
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

@admin_bp.route("/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin.admin_login"))

# ── ADMIN API ─────────────────────────────────────────────────────────────────

@admin_bp.route("/api/stats")
def admin_stats():
    if not is_admin():
        return jsonify({"error": "Unauthorized"}), 403
    total_users       = User.query.count()
    total_predictions = Prediction.query.count()
    total_houses      = House.query.count()
    avg_price = db.session.query(func.avg(Prediction.predicted_price)).scalar() or 0
    max_price = db.session.query(func.max(Prediction.predicted_price)).scalar() or 0
    min_price = db.session.query(func.min(Prediction.predicted_price)).scalar() or 0
    city_counts = db.session.query(House.city, func.count(Prediction.prediction_id))\
        .join(Prediction, House.house_id == Prediction.house_id)\
        .group_by(House.city).order_by(func.count(Prediction.prediction_id).desc()).all()
    type_counts = db.session.query(House.property_type, func.count(Prediction.prediction_id))\
        .join(Prediction, House.house_id == Prediction.house_id)\
        .group_by(House.property_type).all()
    recent = Prediction.query.order_by(Prediction.date.desc()).limit(8).all()
    recent_list = []
    for p in recent:
        u = db.session.get(User, p.user_id)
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

@admin_bp.route("/api/users")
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
            "last_active": last_pred.date.strftime("%d %b %Y") if last_pred else "No activity",
        })
    return jsonify({"users": result})

@admin_bp.route("/api/predictions")
def admin_predictions():
    if not is_admin():
        return jsonify({"error": "Unauthorized"}), 403
    page     = request.args.get("page", 1, type=int)
    per_page = 15
    preds    = Prediction.query.order_by(Prediction.date.desc())\
                .paginate(page=page, per_page=per_page, error_out=False)
    result = []
    for p in preds.items:
        u = db.session.get(User, p.user_id)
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

@admin_bp.route("/api/user-predictions/<int:uid>")
def user_predictions(uid):
    if not is_admin():
        return jsonify({"error": "Unauthorized"}), 403
    user  = db.session.get(User, uid)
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
        "user_name":  user.name  if user else "?",
        "user_email": user.email if user else "?",
        "predictions": result,
    })

@admin_bp.route("/api/delete-user/<int:uid>", methods=["DELETE"])
def admin_delete_user(uid):
    if not is_admin():
        return jsonify({"error": "Unauthorized"}), 403
    user = db.session.get(User, uid)
    if not user:
        return jsonify({"error": "User not found"}), 404
    Prediction.query.filter_by(user_id=uid).delete()
    db.session.delete(user)
    db.session.commit()
    return jsonify({"success": True})

@admin_bp.route("/api/delete-prediction/<int:pid>", methods=["DELETE"])
def admin_delete_prediction(pid):
    if not is_admin():
        return jsonify({"error": "Unauthorized"}), 403
    p = Prediction.query.get(pid)
    if not p:
        return jsonify({"error": "Not found"}), 404
    db.session.delete(p)
    db.session.commit()
    return jsonify({"success": True})
