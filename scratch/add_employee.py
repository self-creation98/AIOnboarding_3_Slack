import os
import sys
from datetime import date
from dotenv import load_dotenv

# Add workspace to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.backend.database import get_supabase
from src.backend.api.employees import _generate_employee_code

def add_employee():
    load_dotenv()
    
    try:
        supabase = get_supabase()
    except Exception as e:
        print(f"Error connecting to Supabase: {e}")
        return

    full_name = "Phạm Thanh Tùng"
    email = "phamthanhtung251098@gmail.com"
    
    # Check if already exists
    existing = supabase.table("employees").select("id").eq("email", email).execute()
    if existing.data:
        print(f"Employee with email {email} already exists. ID: {existing.data[0]['id']}")
        return

    try:
        employee_code = _generate_employee_code(supabase)
    except Exception as e:
        print(f"Error generating code: {e}")
        employee_code = f"NV-{date.today().year}-999"

    insert_data = {
        "employee_code": employee_code,
        "full_name": full_name,
        "email": email,
        "role": "Software Engineer",
        "department": "Engineering",
        "seniority": "junior",
        "start_date": date.today().isoformat(),
        "vai_tro": "nhan_vien_moi",
        "onboarding_status": "pre_boarding",
        "health_score": "green",
    }

    result = supabase.table("employees").insert(insert_data).execute()
    
    if result.data:
        print(f"Successfully added {full_name} ({email}) with ID: {result.data[0]['id']}")
    else:
        print("Failed to add employee.")

if __name__ == "__main__":
    add_employee()
