import requests

BASE_URL = "http://127.0.0.1:5001/api"

# --------------------
# 1️⃣ Login
# --------------------
login_payload = {
    "email": "vinay@example.com",
    "password": "TestPassword123"
}

login_resp = requests.post(f"{BASE_URL}/login", json=login_payload)
print("Login status:", login_resp.status_code)
login_data = login_resp.json()
print(login_data)

if login_resp.status_code != 200:
    print("Login failed. Exiting.")
    exit()

token = login_data["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# --------------------
# 2️⃣ Update profile
# --------------------
update_payload = {
    "goal": "fat loss",
    "gym_time": "evening"
}

update_resp = requests.put(f"{BASE_URL}/profile", json=update_payload, headers=headers)
print("Update profile status:", update_resp.status_code)
print(update_resp.json())

# --------------------
# 3️⃣ Add daily weight
# --------------------
weight_payload = {"weight_kg": 72}

weight_resp = requests.post(f"{BASE_URL}/weight", json=weight_payload, headers=headers)
print("Add weight status:", weight_resp.status_code)
print(weight_resp.json())

# --------------------
# 4️⃣ Start workout session
# --------------------
start_resp = requests.post(f"{BASE_URL}/session/start", headers=headers)
print("Start session status:", start_resp.status_code)
start_data = start_resp.json()
print(start_data)

session_id = start_data.get("session_id")
if not session_id:
    print("Failed to start session. Exiting.")
    exit()

# --------------------
# 5️⃣ End workout session
# --------------------
end_payload = {
    "session_id": session_id,
    "total_exercises": 10,
    "correct_count": 8,
    "incorrect_count": 2,
    "summary": "Good workout!"
}

end_resp = requests.post(f"{BASE_URL}/session/end", json=end_payload, headers=headers)
print("End session status:", end_resp.status_code)
print(end_resp.json())
