from pathlib import Path
import os

APP_NAME = "Merit Allocation System"
VERSION = "2.1.1"  # মাইনর ভার্সন আপডেট

LICENSE_DURATION_DAYS = 365
APP_DATA_DIR_NAME = "MeritAllocationSystem"
LICENSE_FILE_NAME = "license.json"

# ✅ নিরাপত্তা আপডেট: এনভায়রনমেন্ট ভেরিয়েবল থেকে নেওয়া
import os
ADMIN_SECRET_KEY = os.environ.get('MERIT_SECRET_KEY', '')
if not ADMIN_SECRET_KEY:
    # ফallback for development only
    ADMIN_SECRET_KEY = "MERIT_SYSTEM_PRIVATE_SECRET_2025_CHANGE_ME"

TIME_ROLLBACK_TOLERANCE_MINUTES = 5

DB_DIR_NAME = "database"
DB_FILE_NAME = "users.db"

# ✅ নিরাপত্তা আপডেট: ডিফল্ট অ্যাডমিন সরানো হয়েছে
# এখন প্রথম রানে অ্যাডমিন তৈরি করতে হবে
DEFAULT_ADMIN_USERNAME = ""  # খালি রাখা হয়েছে
DEFAULT_ADMIN_PASSWORD = ""  # খালি রাখা হয়েছে
DEFAULT_ADMIN_ROLE = "admin"

# Allocation tuning
TARGET_TOLERANCE = 0.05
ALLOC_SEED = 7
ALLOC_IMPROVE_ROUNDS = 25
ALLOC_SWAP_TRIALS_PER_ROUND = 12000

# Trade allocation
TRADE_TOLERANCE = 0.05
TRADE_MAX_SWAPS = 40000
TRADE_RESTARTS = 12

# ✅ নিরাপত্তা আপডেট: এনক্রিপ্টেড লগ
TAMPER_LOG_FILE = "tamper.log"
TAMPER_LOG_ENCRYPTED = True  # নতুন ফ্ল্যাগ
TAMPER_MAX_BACK_DAYS = 2

# Report defaults
REPORT_TOP_WORST_UNITS = 15

# Constraints
CONSTRAINTS_FILE = "constraints.json"
CONSTRAINTS_HARD_PENALTY = 1_000_000.0
DEFAULT_UNIT_WEIGHT = 1.0

# Deviation Classes
CLASS1_TOLERANCE = 0.05
CLASS2_TOLERANCE = 0.10
VERY_FINE_TOLERANCE = 0.00010

# Developer Info (no change)
DEVELOPER_NAME = "মোঃ আবু বকর ছিদ্দিক"
DEVELOPER_PHONE_1 = "01646236310"
DEVELOPER_PHONE_2 = "01919250491"
DEVELOPER_EMAIL = "siddikjewell2@gmail.com"

# ✅ নিরাপত্তা আপডেট: এনক্রিপশন কী (এনভায়রনমেন্ট থেকে)
ENCRYPTION_KEY = os.environ.get('MERIT_ENCRYPTION_KEY', '')

# ✅ নিরাপত্তা আপডেট: ব্যাকআপ কনফিগারেশন
BACKUP_ENCRYPTED = True
BACKUP_RETENTION_DAYS = 365
AUTO_BACKUP_ENABLED = True