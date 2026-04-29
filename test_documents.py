import requests
import json
import os
import time
import sys

# Standard output encoding for Windows/Linux
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = "http://127.0.0.1:8000"

# Sample test file with a unique fact
TEST_FILE = "rag_test_fact.md"
UNIQUE_FACT = "Mã bí mật để nhận quà tại quầy lễ tân là 'ANTIGRAVITY2026'"

def pp(obj):
    print(json.dumps(obj, indent=2, ensure_ascii=False, default=str))

def run_test():
    # 0. Create test file
    print(f"Creating test file: {TEST_FILE}")
    with open(TEST_FILE, "w", encoding="utf-8") as f:
        f.write(f"# Thông tin quà tặng nhân viên mới\n\n{UNIQUE_FACT}.\n\nVui lòng không tiết lộ mã này ra ngoài.")

    try:
        # 1. Login as HR
        print("\n[1/4] Logging in as Admin...")
        r = requests.post(f"{BASE}/api/auth/login", data={"username": "admin@company.com", "password": "123456"})
        if r.status_code != 200:
            print("❌ Login failed!")
            return
        
        login_data = r.json()
        TOKEN = login_data["access_token"]
        HEADERS = {"Authorization": f"Bearer {TOKEN}"}
        print("✅ Login successful.")

        # 2. Get an employee ID for chat context
        print("\n[2/4] Fetching an employee ID for chat context...")
        r = requests.get(f"{BASE}/api/employees", headers=HEADERS)
        emps = r.json()
        if not emps.get("success") or not emps["data"]:
            print("❌ No employees found to simulate chat.")
            return
        
        EMP_ID = emps["data"][0]["id"]
        print(f"✅ Using employee: {emps['data'][0]['full_name']} ({EMP_ID})")

        # 3. Upload and process file
        print(f"\n[3/4] Uploading {TEST_FILE} to RAG system...")
        with open(TEST_FILE, "rb") as f:
            files = {"file": (TEST_FILE, f, "text/markdown")}
            # We call our new upload-file endpoint
            r = requests.post(
                f"{BASE}/api/documents/upload-file", 
                headers=HEADERS, 
                files=files, 
                data={"category": "Test"}
            )
        
        print(f"Status: {r.status_code}")
        res = r.json()
        if r.status_code == 201 and res.get("success"):
            print(f"✅ Upload successful. Added {res['data']['chunks_added']} chunks.")
        else:
            print("❌ Upload failed!")
            pp(res)
            return

        # 4. Ask the chatbot to verify retrieval
        print("\n[4/4] Verifying RAG retrieval via Chatbot...")
        query = "Mã nhận quà tại lễ tân là gì?"
        print(f"Query: '{query}'")
        
        # Note: Semantic chunking + Chroma index is immediate in this implementation
        time.sleep(2) # Give it a breath
        
        r = requests.post(
            f"{BASE}/api/chat", 
            headers=HEADERS, 
            json={
                "employee_id": EMP_ID,
                "message": query
            }
        )
        
        print(f"Status: {r.status_code}")
        chat_res = r.json()
        if chat_res.get("success"):
            answer = chat_res["data"]["answer"]
            print(f"\n🤖 Chatbot Answer: {answer}")
            
            if "ANTIGRAVITY2026" in answer:
                print("\n" + "★" * 40)
                print("✅ TEST PASSED: RAG found the new document!")
                print("★" * 40)
            else:
                print("\n" + "!" * 40)
                print("❌ TEST FAILED: Chatbot could not find the fact.")
                print("!" * 40)
        else:
            print("❌ Chat failed!")
            pp(chat_res)

    except Exception as e:
        print(f"❌ An error occurred during test: {e}")
    finally:
        # Cleanup
        if os.path.exists(TEST_FILE):
            os.remove(TEST_FILE)
            print(f"\nCleaned up {TEST_FILE}.")

if __name__ == "__main__":
    run_test()
