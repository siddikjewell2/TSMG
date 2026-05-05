#!/usr/bin/env python
from auth.users import UserManager
import getpass

def main():
    manager = UserManager()
    
    print("Create Admin User")
    print("-" * 30)
    
    username = input("Username: ").strip()
    if not username:
        print("Username cannot be empty")
        return
    
    password = getpass.getpass("Password: ")
    confirm = getpass.getpass("Confirm password: ")
    
    if password != confirm:
        print("Passwords do not match")
        return
    
    if manager.create_user(username, password, "admin"):
        print(f"Admin user '{username}' created successfully")
    else:
        print(f"Failed to create user - username may already exist")

if __name__ == "__main__":
    main()