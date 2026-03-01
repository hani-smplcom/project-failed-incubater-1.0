import requests
try:
    response = requests.post("http://127.0.0.1:8000/api/chat", json={"message": "hello"})
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Failed: {e}")
