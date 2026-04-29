import os
import sys
from dotenv import load_dotenv

# Add workspace to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.backend.database import get_supabase

def update_emails():
    # Load .env
    load_dotenv()
    
    try:
        supabase = get_supabase()
    except Exception as e:
        print(f"Error connecting to Supabase: {e}")
        return

    # Fetch all employees
    employees = supabase.table('employees').select('id, email, personal_email').execute()
    
    updated_count = 0
    if employees.data:
        for emp in employees.data:
            updates = {}
            if emp.get('email') and '@company.com' in emp['email']:
                updates['email'] = emp['email'].replace('@company.com', '@gmail.com')
            if emp.get('personal_email') and '@company.com' in emp['personal_email']:
                updates['personal_email'] = emp['personal_email'].replace('@company.com', '@gmail.com')
                
            if updates:
                supabase.table('employees').update(updates).eq('id', emp['id']).execute()
                updated_count += 1
                
    # Fetch all reminder logs
    logs = supabase.table('reminder_logs').select('id, sent_to').execute()
    log_updates = 0
    if logs.data:
        for log in logs.data:
            if log.get('sent_to') and '@company.com' in log['sent_to']:
                new_sent_to = log['sent_to'].replace('@company.com', '@gmail.com')
                supabase.table('reminder_logs').update({'sent_to': new_sent_to}).eq('id', log['id']).execute()
                log_updates += 1
                
    print(f"Updated {updated_count} employees and {log_updates} reminder logs in Database.")

if __name__ == "__main__":
    update_emails()
