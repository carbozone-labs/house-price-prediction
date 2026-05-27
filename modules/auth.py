from flask import Blueprint, request, jsonify, render_template, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from flask_mail import Message
from itsdangerous import URLSafeTimedSerializer
from .models import db, User, Prediction

auth = Blueprint("auth", __name__)

# URLSafeTimedSerializer is initialized in app.py and passed here via init
_s = None
_mail = None

def init_auth(serializer, mail):
    global _s, _mail
    _s = serializer
    _mail = mail

def send_email(to, subject, body):
    try:
        msg = Message(subject, recipients=[to], html=body)
        _mail.send(msg)
    except Exception as e:
        print(f"Email error: {e}")

# ── LOGIN ─────────────────────────────────────────────────────────────────────

@auth.route("/login", methods=["GET", "POST"])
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

# ── REGISTER ──────────────────────────────────────────────────────────────────

@auth.route("/register", methods=["GET", "POST"])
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
        send_email(email, "GharMol mein Aapka Swagat Hai! 🏡", f"""
        <div style="font-family:Arial;max-width:500px;margin:auto;padding:20px;background:#fff8f0;border-radius:12px;">
          <h2 style="color:#FF6700;">🏡 GharMol</h2>
          <p>Namaste <b>{name}</b>!</p>
          <p>Aapka GharMol mein swagat hai. Ab aap 15 major Indian cities mein ghar ki sahi keemat jaan sakte hain.</p>
          <p style="color:#888;font-size:.9rem;">— GharMol Team</p>
        </div>""")
        return jsonify({"success": True, "redirect": "/"})
    return render_template("register.html")

# ── LOGOUT ────────────────────────────────────────────────────────────────────

@auth.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

# ── PROFILE ───────────────────────────────────────────────────────────────────

@auth.route("/profile", methods=["GET"])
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

@auth.route("/profile/update-name", methods=["POST"])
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

@auth.route("/profile/update-password", methods=["POST"])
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

@auth.route("/profile/delete", methods=["DELETE"])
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

# ── FORGOT / RESET PASSWORD ───────────────────────────────────────────────────

@auth.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        data  = request.get_json(force=True)
        email = data.get("email", "").strip().lower()
        user  = User.query.filter_by(email=email).first()
        if not user:
            return jsonify({"success": False, "error": "Yeh email registered nahi hai"})
        token = _s.dumps(email, salt="password-reset")
        link  = url_for("auth.reset_password", token=token, _external=True)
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

@auth.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    try:
        email = _s.loads(token, salt="password-reset", max_age=1800)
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
