# app.py
from flask import Flask, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from datetime import datetime
import subprocess, sys, os, traceback, time, signal
from models import db, User, Weight, Session, Badge, WorkoutSession
from sqlalchemy import text

# ------------------------
# APP SETUP
# ------------------------
app = Flask(__name__)
CORS(app)

app.config['SQLALCHEMY_DATABASE_URI'] = "mysql+pymysql://root:@localhost/fitnessguru"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = "supersecretkey"

db.init_app(app)
jwt = JWTManager(app)

with app.app_context():
    db.create_all()

app.config["JWT_TOKEN_LOCATION"] = ["headers"]
app.config["JWT_HEADER_NAME"] = "Authorization"
app.config["JWT_HEADER_TYPE"] = "Bearer"

@jwt.unauthorized_loader
def unauthorized_callback(callback):
    return jsonify({"msg": "Missing or invalid JWT"}), 401

@jwt.invalid_token_loader
def invalid_token_callback(callback):
    return jsonify({"msg": "Invalid token"}), 422

# ------------------------
# LIVE REPS STORE
# ------------------------
latest_reps = {}

# ------------------------
# BASIC ROUTES
# ------------------------
@app.route("/")
def home():
    return "AI Fitness Coach Backend Running!"

@app.route("/register", methods=["POST"])
def register():
    try:
        data = request.get_json(force=True)
        if not data:
            return jsonify({"msg": "No JSON received"}), 400

        username = data.get("username")
        password = data.get("password")
        email = data.get("email")

        if not username or not password:
            return jsonify({"msg": "Username and password are required"}), 400

        if User.query.filter_by(name=username).first():
            return jsonify({"msg": "Username already exists"}), 400

        if email and User.query.filter_by(email=email).first():
            return jsonify({"msg": "Email already registered"}), 400

        hashed_pw = generate_password_hash(password)
        new_user = User(
            name=username,
            email=email,
            password_hash=hashed_pw,
            age=data.get("age"),
            height_cm=data.get("height_cm"),
            weight_kg=data.get("weight_kg"),
            goal=data.get("goal"),
            health_issues=data.get("health_issues"),
            implants=data.get("implants"),
            gym_time=data.get("gym_time")
        )
        db.session.add(new_user)
        db.session.commit()
        return jsonify({"msg": "User registered successfully"}), 201
    except Exception as e:
        db.session.rollback()
        traceback.print_exc()
        return jsonify({"msg": "Error registering user", "error": str(e)}), 500

@app.route("/login", methods=["POST"])
def login():
    try:
        data = request.get_json(force=True)
        if not data:
            return jsonify({"msg": "No JSON received"}), 400

        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            return jsonify({"msg": "Username and password required"}), 400

        user = User.query.filter_by(name=username).first()
        if not user or not check_password_hash(user.password_hash, password):
            return jsonify({"msg": "Invalid username or password"}), 401

        token = create_access_token(identity=str(user.id))

        return jsonify({
            "token": token,
            "username": user.name,
            "user_id": str(user.id)
        }), 200
    except Exception as e:
        traceback.print_exc()
        return jsonify({"msg": "Error during login", "error": str(e)}), 500

@app.route("/api/me", methods=["GET"])
@jwt_required()
def get_user_info():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    if not user:
        return jsonify({"msg": "User not found"}), 404
    return jsonify({
        "username": user.name,
        "email": user.email,
        "weight_kg": user.weight_kg,
        "goal": user.goal
    })

# ------------------------
# WEIGHTS
# ------------------------
@app.route("/api/weights", methods=["GET", "POST"])
@jwt_required()
def handle_weights():
    user_id = get_jwt_identity()
    if request.method == "POST":
        try:
            data = request.get_json(force=True)
            weight_val = data.get("weight")
            date_str = data.get("date")
            if weight_val is None:
                return jsonify({"msg": "Weight required"}), 400
            date_obj = datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else datetime.utcnow().date()
            new_w = Weight(user_id=user_id, weight=float(weight_val), date=date_obj)
            db.session.add(new_w)
            db.session.commit()
            return jsonify({"msg": "Weight added successfully"}), 201
        except Exception as e:
            db.session.rollback()
            traceback.print_exc()
            return jsonify({"msg": "Error adding weight", "error": str(e)}), 500
    else:
        records = Weight.query.filter_by(user_id=user_id).order_by(Weight.date.asc()).all()
        return jsonify([{"weight": r.weight, "date": r.date.strftime("%Y-%m-%d")} for r in records]), 200

# ------------------------
# SESSIONS
# ------------------------
@app.route("/api/sessions", methods=["GET", "POST"])
@jwt_required()
def handle_sessions():
    user_id = get_jwt_identity()
    if request.method == "POST":
        try:
            data = request.get_json(force=True)
            exercise = data.get("exercise")
            date_str = data.get("date")
            reps = data.get("reps")
            duration = data.get("duration")
            calories = data.get("calories")
            if not exercise or not date_str:
                return jsonify({"msg": "Exercise and date required"}), 400
            date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
            new_s = Session(user_id=user_id, exercise=exercise, reps=reps, duration=duration, calories=calories, date=date_obj)
            db.session.add(new_s)
            db.session.commit()
            return jsonify({"msg": "Workout session added successfully"}), 201
        except Exception as e:
            db.session.rollback()
            traceback.print_exc()
            return jsonify({"msg": "Error adding session", "error": str(e)}), 500
    else:
        recs = Session.query.filter_by(user_id=user_id).order_by(Session.date.asc()).all()
        return jsonify([{"exercise": r.exercise, "reps": r.reps, "duration": r.duration, "calories": r.calories, "date": r.date.strftime("%Y-%m-%d")} for r in recs]), 200

# ------------------------
# BADGES
# ------------------------
@app.route("/api/badges", methods=["GET"])
@jwt_required()
def handle_badges():
    user_id = get_jwt_identity()
    recs = Badge.query.filter_by(user_id=user_id).order_by(Badge.date.asc()).all()
    return jsonify([{"title": r.title, "date": r.date.strftime("%Y-%m-%d")} for r in recs]), 200

# ------------------------
# START / STOP EXERCISE (LIVE)
# ------------------------
exercise_process = None

@app.route("/api/start_exercise", methods=["POST"])
@jwt_required()
def start_exercise():
    global exercise_process, latest_reps

    if exercise_process and exercise_process.poll() is None:
        return jsonify({"status": "error", "message": "Exercise already running"}), 400

    data = request.get_json(force=True)
    exercise_name = data.get("exercise")
    if not exercise_name:
        return jsonify({"status": "error", "message": "No exercise provided"}), 400

    try:
        user_id = get_jwt_identity()
        script_path = os.path.join(os.getcwd(), "check_exercise.py")
        started_at = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        latest_reps[str(user_id)] = {
            "exercise": exercise_name,
            "correct": 0,
            "incorrect": 0,
            "started_at": started_at,
            "updated_at": time.time()
        }

        if os.name == "nt":
            exercise_process = subprocess.Popen(
                [sys.executable, script_path, exercise_name, str(user_id)],
                creationflags=subprocess.CREATE_NEW_CONSOLE
            )
        else:
            exercise_process = subprocess.Popen(
                [sys.executable, script_path, exercise_name, str(user_id)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                preexec_fn=os.setsid
            )
        return jsonify({"status": "success", "message": f"Started {exercise_name}"}), 200
    except Exception as e:
        traceback.print_exc()
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/api/stop_exercise", methods=["POST"])
@jwt_required()
def stop_exercise():
    global exercise_process, latest_reps
    user_id = get_jwt_identity()

    if not exercise_process or exercise_process.poll() is not None:
        exercise_process = None
        return jsonify({"status": "error", "message": "No exercise running"}), 400

    try:
        # terminate process
        if os.name == "nt":
            exercise_process.terminate()
        else:
            os.killpg(os.getpgid(exercise_process.pid), signal.SIGTERM)

        exercise_process = None

        snapshot = latest_reps.get(str(user_id), None)
        if snapshot:
            exercise_name = snapshot.get("exercise", "unknown")
            correct = int(snapshot.get("correct", 0))
            incorrect = int(snapshot.get("incorrect", 0))
            started_at_str = snapshot.get("started_at")
            ended_at_dt = datetime.utcnow()
            ended_at_str = ended_at_dt.strftime("%Y-%m-%d %H:%M:%S")
        else:
            exercise_name = "unknown"
            correct = 0
            incorrect = 0
            started_at_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
            ended_at_str = started_at_str

        total_ex = correct + incorrect
        summary = f"Correct: {correct}, Incorrect: {incorrect}"

        sql = """
        INSERT INTO workout_sessions
        (user_id, exercise_name, started_at, ended_at, total_exercises, correct_count, incorrect_count, summary)
        VALUES (:user_id, :exercise_name, :started_at, :ended_at, :total_ex, :correct, :incorrect, :summary)
        """

        params = {
            "user_id": int(user_id),
            "exercise_name": exercise_name,
            "started_at": started_at_str,
            "ended_at": ended_at_str,
            "total_ex": total_ex,
            "correct": correct,
            "incorrect": incorrect,
            "summary": summary
        }

        with db.engine.connect() as conn:
            conn.execute(text(sql), params)
            conn.commit()

        latest_reps.pop(str(user_id), None)

        return jsonify({"status": "success", "message": "Exercise stopped and saved"}), 200

    except Exception as e:
        traceback.print_exc()
        return jsonify({"status": "error", "message": str(e)}), 500

# ------------------------
# LIVE REPS
# ------------------------
@app.route("/api/reps", methods=["POST"])
def receive_reps_post():
    try:
        data = request.get_json(force=True)
        user_id = str(data.get("user_id"))
        exercise_name = data.get("exercise")
        correct = int(data.get("correct", 0))
        incorrect = int(data.get("incorrect", 0))
        timestamp = float(data.get("timestamp", time.time()))

        if not user_id:
            return jsonify({"msg": "user_id required"}), 400

        latest_reps[user_id] = {
            "exercise": exercise_name,
            "correct": correct,
            "incorrect": incorrect,
            "started_at": latest_reps.get(user_id, {}).get("started_at", datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")),
            "updated_at": timestamp
        }
        return jsonify({"msg": "ok"}), 200
    except Exception as e:
        traceback.print_exc()
        return jsonify({"msg": "error", "error": str(e)}), 500

@app.route("/api/reps", methods=["GET"])
@jwt_required()
def get_reps_get():
    user_id = str(get_jwt_identity())
    snapshot = latest_reps.get(user_id)
    if not snapshot:
        return jsonify({"exercise": None, "correct": 0, "incorrect": 0, "updated_at": time.time()}), 200
    return jsonify(snapshot), 200

# ------------------------
# WORKOUT HISTORY
# ------------------------
@app.route("/api/workout_history", methods=["GET"])
@jwt_required()
def workout_history():
    user_id = int(get_jwt_identity())
    try:
        sql = """
        SELECT id, user_id, exercise_name, started_at, ended_at, total_exercises, correct_count, incorrect_count, summary
        FROM workout_sessions
        WHERE user_id = :uid
        ORDER BY started_at ASC
        """
        rows = []
        with db.engine.connect() as conn:
            res = conn.execute(text(sql), {"uid": user_id})
            for r in res:
                rows.append({
                    "id": r[0],
                    "user_id": r[1],
                    "exercise_name": r[2],
                    "started_at": r[3].strftime("%Y-%m-%d %H:%M:%S") if r[3] else None,
                    "ended_at": r[4].strftime("%Y-%m-%d %H:%M:%S") if r[4] else None,
                    "total_exercises": r[5],
                    "correct": r[6],
                    "incorrect": r[7],
                    "summary": r[8]
                })
        return jsonify(rows), 200
    except Exception as e:
        traceback.print_exc()
        return jsonify({"msg": "error", "error": str(e)}), 500

# ------------------------
# SAVE WORKOUT SESSION (manual mode)
# ------------------------
@app.route("/api/save_workout_session", methods=["POST"])
@jwt_required()
def save_workout_session():
    user_id = get_jwt_identity()
    data = request.get_json(force=True)

    exercise_name = data.get("exercise")
    correct_count = int(data.get("correct_count", 0))
    incorrect_count = int(data.get("incorrect_count", 0))
    started_at = data.get("started_at")
    ended_at = data.get("ended_at")
    summary = data.get("summary", "")

    if not exercise_name:
        return jsonify({"error": "Exercise name is required"}), 400

    try:
        started_dt = datetime.fromisoformat(started_at) if started_at else datetime.utcnow()
    except:
        started_dt = datetime.utcnow()

    try:
        ended_dt = datetime.fromisoformat(ended_at) if ended_at else datetime.utcnow()
    except:
        ended_dt = datetime.utcnow()

    total_ex = correct_count + incorrect_count

    try:
        new_ws = WorkoutSession(
            user_id=int(user_id),
            exercise=exercise_name,
            started_at=started_dt,
            ended_at=ended_dt,
            correct_count=correct_count,
            incorrect_count=incorrect_count,
            summary=summary
        )
        db.session.add(new_ws)
        db.session.commit()
        return jsonify({"message": "Workout session saved successfully!"}), 200
    except Exception as e:
        db.session.rollback()
        traceback.print_exc()
        return jsonify({"error": "Failed to save workout session", "error_detail": str(e)}), 500

# ------------------------
# RUN SERVER
# ------------------------
if __name__ == "__main__":
    print("Starting Flask on port 5001...")
    app.run(debug=True, port=5001)
