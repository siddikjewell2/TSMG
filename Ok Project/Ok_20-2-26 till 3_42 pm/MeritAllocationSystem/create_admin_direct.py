# create_admin_direct.py
import os
import sqlite3

print("="*50)
print("MERIT ALLOCATION SYSTEM - DIRECT ADMIN CREATION")
print("="*50)

# এনভায়রনমেন্ট ভেরিয়েবল সেট
os.environ['MERIT_SECRET_KEY'] = 'direct_key_2025'
os.environ['MERIT_ENCRYPTION_KEY'] = 'direct_enc_key_2025'

from auth.users import UserManager

# ডাটাবেজ ডিরেক্টরি তৈরি
os.makedirs('database', exist_ok=True)

# ইউজার ম্যানেজার
user_manager = UserManager()

# বিদ্যমান ইউজার চেক
users = user_manager.get_all_users()
if users:
    print(f"\nExisting users: {[u.username for u in users]}")
    choice = input("Delete all and create new? (y/n): ")
    if choice.lower() == 'y':
        # ডাটাবেজ ফাইল ডিলিট
        db_path = os.path.join('database', 'users.db')
        if os.path.exists(db_path):
            os.remove(db_path)
            print("Database deleted")
        # নতুন ইউজার ম্যানেজার
        user_manager = UserManager()

# নতুন অ্যাডমিন তৈরি
print("\nCreate Admin User")
print("-" * 30)

username = input("Username [admin]: ") or "admin"
password = input("Password [admin123]: ") or "admin123"
full_name = input("Full Name [Administrator]: ") or "Administrator"

success = user_manager.create_user(
    username=username,
    password=password,
    role="admin",
    full_name=full_name,
    created_by="SYSTEM"
)

if success:
    print(f"\n✅ User '{username}' created successfully!")
    print(f"Username: {username}")
    print(f"Password: {password}")
    print("\nNow run: python main.py")
else:
    print("\n❌ Failed to create user")