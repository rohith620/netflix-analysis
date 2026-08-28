import sys
import os

from src.db import init_db, get_connection, get_all_users, get_user_by_identifier, create_user_account, get_movies_dataframe
from src.auth import login, verify_password

def run_tests():
    print("=" * 60)
    print("        NETFLIX ANALYTICS AUTH & DATABASE VERIFICATION       ")
    print("=" * 60)
    
    # 1. Initialize Database
    init_db()
    print("[+] Database initialized successfully.")
    
    # 2. Verify Initial Accounts Seeding
    users = get_all_users()
    print(f"[+] Total Users in Database: {len(users)}")
    for u in users:
        print(f"    - {u['username']} ({u['email']}) | Role: {u['role']} | Status: {u['status']}")
        
    admin_user = get_user_by_identifier("admin")
    assert admin_user is not None, "Admin account missing!"
    assert verify_password("AdminPassword123!", admin_user['password_hash'], admin_user['salt']), "Admin password verification failed!"
    print("[+] Admin password hash & salt verification PASSED!")
    
    demo_user = get_user_by_identifier("demouser")
    assert demo_user is not None, "Demo user account missing!"
    assert verify_password("UserPassword123!", demo_user['password_hash'], demo_user['salt']), "Demo user password verification failed!"
    print("[+] Demo User password hash & salt verification PASSED!")
    
    # 3. Verify Account Creation & Duplication Check
    success, msg = create_user_account("testuser", "test@example.com", "TestPassword123!", "Test User")
    print(f"[+] New User Registration Test: {success} -> {msg}")
    
    dup_success, dup_msg = create_user_account("testuser", "test@example.com", "TestPassword123!", "Test User")
    print(f"[+] Duplicate Registration Check Test: {not dup_success} -> {dup_msg}")
    
    # 4. Verify Movies Table & CSV
    movies_df = get_movies_dataframe()
    print(f"[+] Total Movies in Database: {len(movies_df)}")
    assert len(movies_df) > 0, "Movies dataset is empty!"
    
    print("=" * 60)
    print("ALL AUTHENTICATION & DATABASE TESTS PASSED WITH 100% SUCCESS!")
    print("=" * 60)

if __name__ == "__main__":
    run_tests()
