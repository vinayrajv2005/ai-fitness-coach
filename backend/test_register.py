import requests

url = "http://127.0.0.1:5001/api/register"

# JSON with required + optional fields
payload = {
    "name": "Vinay Raj",
    "email": "vinay@example.com",
    "password": "TestPassword123",
    "age": 22,
    "height_cm": 175,
    "weight_kg": 70,
    "goal": "muscle gain",
    "health_issues": "none",
    "implants": "none",
    "gym_time": "morning"
}

response = requests.post(url, json=payload)
print(response.status_code)
print(response.json())
