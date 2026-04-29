
import requests
import json
import sys
import time

BASE_URL = "http://127.0.0.1:8002"

def test_chatbot():
    print("=== Chatbot Integration Test (Optimized) ===")
    
    # 1. Login
    login_payload = {"username": "test@company.com", "password": "123456"}
    r = requests.post(f"{BASE_URL}/api/auth/login", data=login_payload)
    auth_data = r.json()
    token = auth_data["access_token"]
    employee_id = auth_data["user"]["id"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Send Message (Cache Miss case)
    print("\nSending message (FULL RAG PASS)...")
    chat_payload = {
        "employee_id": employee_id,
        "message": "Công ty có quy định gì về bảo mật thông tin không?"
    }
    
    start = time.time()
    r = requests.post(f"{BASE_URL}/api/chat", json=chat_payload, headers=headers)
    end = time.time()
    
    result = r.json()
    print("-" * 30)
    if result.get("success"):
        print(f"Answer: {result['data']['answer'][:100]}...")
        print(f"Sources: {result['data']['sources']}")
        print(f"Actions: {result['data']['actions_taken']}")
    print("-" * 30)
    print(f"Time taken: {end - start:.2f}s")

if __name__ == "__main__":
    test_chatbot()
