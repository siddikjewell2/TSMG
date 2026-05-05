# setup.py
import os
import sys
from auth.users import UserManager
from getpass import getpass

def setup_first_run():
    """প্রথমবার রানের জন্য সেটআপ"""
    
    print("\n" + "="*50)
    print("MERIT ALLOCATION SYSTEM - FIRST TIME SETUP")
    print("="*50)
    
    # এনভায়রনমেন্ট ভেরিয়েবল চেক
    if not os.environ.get('MERIT_SECRET_KEY'):
        print("\n⚠️  MERIT_SECRET_KEY environment variable not set!")
        print("Setting temporary key for setup...")
        os.environ['MERIT_SECRET_KEY'] = 'temp_setup_key_2025'
    
    if not os.environ.get('MERIT_ENCRYPTION_KEY'):
        print("Setting temporary encryption key for setup...")
        os.environ['MERIT_ENCRYPTION_KEY'] = 'temp_encryption_key_2025'
    
    # ইউজার ম্যানেজার
    try:
        user_manager = UserManager()
    except Exception as e:
        print(f"\n❌ Error initializing UserManager: {e}")
        return False
    
    # কোনো ইউজার আছে কিনা চেক
    try:
        users = user_manager.get_all_users()
    except Exception as e:
        print(f"\n❌ Error reading users: {e}")
        print("Database might be corrupted. Try deleting database/users.db")
        return False
    
    if not users:
        print("\nFirst time setup - Create Admin User")
        print("-" * 40)
        
        while True:
            username = input("Admin Username: ").strip()
            if not username:
                print("❌ Username cannot be empty")
                continue
            if len(username) < 3:
                print("❌ Username must be at least 3 characters")
                continue
            break
        
        while True:
            password = getpass("Admin Password: ")
            if len(password) < 8:
                print("❌ Password must be at least 8 characters")
                continue
            confirm = getpass("Confirm Password: ")
            if password != confirm:
                print("❌ Passwords do not match")
                continue
            break
        
        full_name = input("Full Name (optional): ").strip()
        
        try:
            if user_manager.create_user(
                username=username,
                password=password,
                role="admin",
                full_name=full_name,
                created_by="SYSTEM"
            ):
                print(f"\n✅ Admin user '{username}' created successfully!")
                print("\nSetup complete! You can now run: python main.py")
                return True
            else:
                print("\n❌ Failed to create admin user")
                return False
        except Exception as e:
            print(f"\n❌ Error creating user: {e}")
            return False
    else:
        print(f"\n✅ Users already exist: {[u.username for u in users]}")
        print("No setup needed. Run: python main.py")
        return True


def reset_database():
    """ডাটাবেজ রিসেট করার জন্য হেল্পার ফাংশন"""
    print("\n" + "="*50)
    print("DATABASE RESET UTILITY")
    print("="*50)
    print("This will DELETE all users and reset the database!")
    
    confirm = input("\nAre you sure? (yes/no): ")
    if confirm.lower() == 'yes':
        db_path = os.path.join('database', 'users.db')
        if os.path.exists(db_path):
            os.remove(db_path)
            print(f"✅ Deleted: {db_path}")
        else:
            print("Database file not found")
    
    # ব্যাকআপ ফাইলও ডিলিট
    backup_dir = os.path.join('database', 'backups')
    if os.path.exists(backup_dir):
        import shutil
        shutil.rmtree(backup_dir)
        print(f"✅ Deleted backups")
    
    print("\nDatabase reset complete. Run setup again.")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--reset', action='store_true', help='Reset database')
    args = parser.parse_args()
    
    if args.reset:
        reset_database()
    else:
        setup_first_run()