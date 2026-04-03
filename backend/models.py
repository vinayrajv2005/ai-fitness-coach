from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date

db = SQLAlchemy()

# -----------------------------
# USER MODEL
# -----------------------------
class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

    age = db.Column(db.Integer)
    height_cm = db.Column(db.Float)
    weight_kg = db.Column(db.Float)
    goal = db.Column(db.String(20))
    health_issues = db.Column(db.Text)
    implants = db.Column(db.Text)
    gym_time = db.Column(db.String(20))

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    weights = db.relationship("Weight", backref="user", cascade="all, delete-orphan")
    sessions = db.relationship("Session", backref="user", cascade="all, delete-orphan")
    badges = db.relationship("Badge", backref="user", cascade="all, delete-orphan")


# -----------------------------
# WEIGHT LOG
# -----------------------------
class Weight(db.Model):
    __tablename__ = "weights"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    weight = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, default=date.today)


# -----------------------------
# WORKOUT SESSION (RENAMED)
# -----------------------------
class Session(db.Model):
    __tablename__ = "sessions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    exercise = db.Column(db.String(80))
    reps = db.Column(db.Integer)
    calories = db.Column(db.Float)
    duration = db.Column(db.Float)
    date = db.Column(db.Date, default=date.today)


# -----------------------------
# BADGES (RENAMED Achievement -> Badge)
# -----------------------------
class Badge(db.Model):
    __tablename__ = "badges"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    title = db.Column(db.String(100))
    date = db.Column(db.DateTime, default=datetime.utcnow)
    
    
    
    
    
# -----------------------------
# WORKOUT_SESSIONS TABLE
# -----------------------------
class WorkoutSession(db.Model):
    __tablename__ = "workout_sessions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    exercise = db.Column(db.String(80), nullable=False)

    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    ended_at = db.Column(db.DateTime)

    correct_count = db.Column(db.Integer, default=0)
    incorrect_count = db.Column(db.Integer, default=0)

    summary = db.Column(db.Text)

    user = db.relationship("User", backref="workout_sessions")

