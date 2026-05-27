from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = "user"
    user_id    = db.Column(db.Integer, primary_key=True)
    name       = db.Column(db.String(100), nullable=False)
    email      = db.Column(db.String(120), unique=True, nullable=False)
    password   = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    predictions = db.relationship("Prediction", backref="user", lazy=True)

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
