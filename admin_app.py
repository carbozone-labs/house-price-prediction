from flask import Flask
import os

from modules.models import db
from modules.admin import admin_bp

app = Flask(__name__, template_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates'))
app.secret_key = "gharmol_admin_2024"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///gharmol.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# ── INIT EXTENSIONS ───────────────────────────────────────────────────────────
db.init_app(app)

# ── REGISTER BLUEPRINTS ───────────────────────────────────────────────────────
app.register_blueprint(admin_bp)

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True, port=5002)
