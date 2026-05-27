from flask import Flask, render_template, session
from flask_mail import Mail
from itsdangerous import URLSafeTimedSerializer
import joblib, json, os

from modules.models import db
from modules.auth import auth, init_auth
from modules.prediction import prediction_bp, init_prediction

app = Flask(__name__, template_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates'))
app.secret_key = "gharmol_customer_2024"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///gharmol.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# ── EMAIL CONFIG ──────────────────────────────────────────────────────────────
app.config["MAIL_SERVER"]        = "smtp.gmail.com"
app.config["MAIL_PORT"]          = 587
app.config["MAIL_USE_TLS"]       = True
app.config["MAIL_USERNAME"]      = "gharmolapp@gmail.com"
app.config["MAIL_PASSWORD"]      = "your_app_password"
app.config["MAIL_DEFAULT_SENDER"] = ("GharMol", "gharmolapp@gmail.com")

# ── INIT EXTENSIONS ───────────────────────────────────────────────────────────
db.init_app(app)
mail = Mail(app)
s    = URLSafeTimedSerializer(app.secret_key)

# ── LOAD ML MODEL ─────────────────────────────────────────────────────────────
BASE  = os.path.dirname(os.path.abspath(__file__))
model = joblib.load(os.path.join(BASE, "india_model.pkl"))
with open(os.path.join(BASE, "india_model_stats.json"), encoding="utf-8") as f:
    stats = json.load(f)

# ── INJECT DEPENDENCIES INTO MODULES ─────────────────────────────────────────
init_auth(s, mail)
init_prediction(model, stats, mail)

# ── REGISTER BLUEPRINTS ───────────────────────────────────────────────────────
app.register_blueprint(auth)
app.register_blueprint(prediction_bp)

# ── MAIN ROUTE ────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    from modules.models import User
    user = None
    if "user_id" in session:
        user = db.session.get(User, session["user_id"])
    return render_template("index.html", stats=stats, user=user)

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True, port=5001)
