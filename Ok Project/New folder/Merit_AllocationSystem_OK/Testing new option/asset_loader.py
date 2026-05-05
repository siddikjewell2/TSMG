import os
import sys

def get_asset_path(relative_path):
    """EXE এবং ডেভেলপমেন্ট মোডে asset-এর সঠিক পাথ রিটার্ন করে"""
    try:
        # PyInstaller created temp folder
        base_path = sys._MEIPASS
    except AttributeError:
        # Normal development path
        base_path = os.path.abspath(".")
    
    return os.path.join(base_path, relative_path)

def asset_exists(relative_path):
    """Asset ফাইলটি আছে কিনা চেক করে"""
    path = get_asset_path(relative_path)
    return os.path.exists(path)