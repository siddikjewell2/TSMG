================================================================================
                    MERIT ALLOCATION SYSTEM
        Complete Software Analysis & Documentation
================================================================================

PROJECT NAME: Merit Allocation System (MAS)
VERSION: 2.0.0
DEVELOPER: Md Abu Bokar Siddique (Sgt RTD, BSM Education)
ORGANIZATION: RootTOP Limited
CLIENT: Artillery Training Regiment, Army
================================================================================


TABLE OF CONTENTS
=================
1. Executive Summary
2. System Overview
3. Features & Functionality
4. Technical Architecture
5. Algorithm Details
6. Installation Guide
7. User Manual
8. Security Features
9. Troubleshooting
10. Developer Information
11. License & Support


================================================================================
1. EXECUTIVE SUMMARY
================================================================================

The Merit Allocation System (MAS) is a comprehensive desktop software solution 
developed for the Artillery Centre of the Army. It automates the complex process of distributing recruits 
to different units and trades based on their merit positions, ranks, and 
departmental preferences.

This system implements the TSMG (Total Sum Multiple Great) method, 
originally conceptualized under the guidance of CI Cornel Hasinul Haque 
and Cornel Anwar, making it the first automated allocation system in the 
Artillery Corps.

================================================================================
2. SYSTEM OVERVIEW
================================================================================

2.1 Purpose
-----------
The software eliminates manual, time-consuming allocation processes by 
providing automated, optimized distribution of recruits to:

- Different Units (Unit Distribution Module)
- Different Trades (Trade Distribution Module)

2.2 Key Benefits
----------------
✓ Reduces allocation time from days to minutes
✓ Ensures fair distribution based on merit
✓ Eliminates human bias and errors
✓ Provides detailed quality reports
✓ Maintains complete audit trail
✓ Works offline - no internet required
✓ Supports Bangla language (Bijoy & Unicode)

2.3 Target Users
----------------
- Training Regiment Administration
- Unit Commanders
- Administrative Staff
- System Administrators

================================================================================
3. FEATURES & FUNCTIONALITY
================================================================================

3.1 UNIT DISTRIBUTION MODULE
-----------------------------
This module distributes recruits to different units based on:

| Feature                    | Description                                         |
|----------------------------|-----------------------------------------------------|
| Merit-Based Allocation     | Higher merit gets priority                          |
| Rank-Based Allocation      | Distribution within same rank groups                |
| Fixed Unit Support         | Lock specific recruits to designated units          |
| Excel Import/Export        | Load student data and export results                |
| Swap Optimization          | Improves distribution through smart swapping        |
| Quality Reporting          | Deviation analysis and metrics                      |
| Unit Overview Table        | Shows COUNT, LOCKED, SUM, AVG, DEV, STATUS          |
| Unit Members Table         | Detailed view of each unit's members                |

3.2 TRADE DISTRIBUTION MODULE
------------------------------
This module distributes recruits to different trades based on:

| Feature                    | Description                                         |
|----------------------------|-----------------------------------------------------|
| Department Grouping        | SCIENCE / ARTS / OTHERS classification              |
| Science Quota Management   | Separate quota for Science students                 |
| Arts Quota Management      | Separate quota for Arts students                    |
| Merit Normalization        | Converts raw merit to 0-1 scale                     |
| Fixed Trade Support        | Lock specific recruits to designated trades         |
| Allowed Departments        | Configure which departments can get which trades    |
| Trade Overview Table       | Shows GROUP, TRADE, COUNT, AVG, DEVIATION           |
| Trade Members Table        | Detailed view of each trade's assigned recruits     |

3.3 USER MANAGEMENT
--------------------
| Feature                    | Description                                         |
|----------------------------|-----------------------------------------------------|
| Admin Role                 | Full system access                                  |
| User Role                  | Limited access (view only)                          |
| Password Hashing           | SHA-256 encryption                                  |
| Login Attempt Limit        | 5 attempts, then 15-minute lockout                  |
| Session Management         | Logout button available                             |
| Admin Panel                | Create users, change passwords                      |

3.4 LICENSE MANAGEMENT
-----------------------
| Feature                    | Description                                         |
|----------------------------|-----------------------------------------------------|
| Machine Binding            | License tied to specific computer                   |
| 365-Day License            | Annual renewal required                             |
| HMAC-SHA256 Signature      | Tamper-proof license validation                     |
| Renewal Key Generation     | Admin tool generates new licenses                   |
| Machine Code Display       | Users can see their machine code                    |
| License Status Display     | Shows expiry date and days left                     |

3.5 REPORTING & EXPORT
-----------------------
| Feature                    | Description                                         |
|----------------------------|-----------------------------------------------------|
| Excel Export               | Saves allocation results to .xlsx format            |
| Summary Sheet              | Unit/trade overview with statistics                 |
| Details Sheet              | Complete list of all assignments                    |
| Meta Sheet                 | Export metadata (date, overall avg)                 |
| Quality Report             | Deviation analysis and graphs                       |
| Export Options             | Choose which columns to include                     |

================================================================================
4. TECHNICAL ARCHITECTURE
================================================================================

4.1 TECHNOLOGY STACK
--------------------
| Category           | Technology          | Version    |
|--------------------|---------------------|------------|
| Programming Language| Python              | 3.9+       |
| GUI Framework      | PyQt6               | 6.6.1      |
| Database           | SQLite              | 3.x        |
| Data Processing    | Pandas              | 2.1.4      |
| Excel Handling     | OpenPyXL            | 3.1.2      |
| Visualization      | Matplotlib          | 3.8.2      |
| Numerical          | NumPy               | 1.26.3     |
| Build Tool         | PyInstaller         | 6.18.0     |

4.2 SYSTEM REQUIREMENTS
------------------------
| Component          | Minimum             | Recommended        |
|--------------------|---------------------|--------------------|
| Operating System   | Windows 10          | Windows 11         |
| Architecture       | 64-bit              | 64-bit             |
| RAM                | 4 GB                | 8 GB               |
| Disk Space         | 500 MB              | 1 GB               |
| Display Resolution | 1280×800            | 1920×1080          |
| Python Version     | 3.9+                | 3.12               |

4.3 PROJECT STRUCTURE
----------------------
MeritAllocationSystem/
│
├── auth/                       # User authentication
│   ├── users.py                # Database operations
│   └── login_window.py         # Login UI
│
├── dialogs/                    # Dialog windows
│   ├── admin_panel.py          # Admin management
│   ├── renewal_dialog.py       # License renewal
│   ├── export_options_dialog.py
│   ├── report_dialog.py
│   └── trade_distribution_window.py
│
├── license/                    # License management
│   ├── license_manager.py      # License validation
│   ├── machine_id.py           # Machine fingerprint
│   └── admin_tool.py           # Admin renewal tool
│
├── assets/                     # Images & logos
│   ├── one.png
│   ├── two.png
│   └── three.png
│
├── database/                   # SQLite database
│   └── users.db
│
├── allocator.py                # Unit allocation algorithm
├── trade_allocator.py          # Trade allocation algorithm
├── data_loader.py              # Excel data loading
├── quota_loader.py             # Quota data loading
├── exporter.py                 # Excel export
├── dashboard.py                # Main dashboard UI
├── main_dashboard.py           # Tabbed dashboard
├── config.py                   # Configuration
├── utils.py                    # Utilities
├── bangla_render.py            # Bangla text rendering
├── main.py                     # Entry point
└── requirements.txt            # Dependencies

================================================================================
5. ALGORITHM DETAILS
================================================================================

5.1 UNIT DISTRIBUTION ALGORITHM
--------------------------------

Step 1: Data Loading
--------------------
- Load student data (ID, Name, Department, Merit, FixedUnit, Rank)
- Load quota data (Unit -> Rank -> Count)

Step 2: Fixed Unit Placement
----------------------------
- Students with valid FixedUnit are placed first
- Quota is reduced accordingly

Step 3: Group by Rank
---------------------
- Remaining students grouped by rank
- Each rank processed separately

Step 4: Greedy Allocation
--------------------------
- Students are taken alternating (high/low merit)
- For each student, find unit with best score
- Score = abs(new_avg - target_avg)

Step 5: Swap Optimization
--------------------------
- Only swaps within same rank
- Maximum 60 rounds of optimization
- 12,000 swap trials per round
- Accepts swap if it improves max deviation

Step 6: Convergence Check
--------------------------
- Runs 80 iterations with different seeds
- Stops if no improvement for 10 iterations
- Returns best result

5.2 TRADE DISTRIBUTION ALGORITHM
---------------------------------

Step 1: Merit Normalization
---------------------------
normalized_score = 1 - (raw_merit - min_merit) / (max_merit - min_merit)
Result: 0 to 1 scale (higher = better)

Step 2: Department Group Detection
----------------------------------
- Keywords "science" → SCIENCE group
- Keywords "arts", "commerce", "business" → ARTS group
- Others → OTHERS group

Step 3: Fixed Trade Placement
-----------------------------
- Students with valid FixedTrade placed first
- Respects department group restrictions

Step 4: Greedy Allocation
--------------------------
- Separate processing for SCIENCE and NON-SCIENCE
- Alternate high/low merit picking
- Choose trade minimizing deviation from target

Step 5: Swap Optimization
--------------------------
- 40,000 swaps per round
- 12 random restarts
- Swaps only within same department group

5.3 QUALITY METRICS
--------------------
| Metric              | Formula                                      |
|--------------------|----------------------------------------------|
| Unit Average       | Sum of merits in unit / Count of students   |
| Deviation          | Unit Average - Overall Average               |
| Max Abs Dev        | max(|deviation| for all units)               |
| Mean Abs Dev       | sum(|deviation|) / number_of_units           |
| Within Tolerance % | (units within ±0.05 / total_units) × 100     |

================================================================================
6. INSTALLATION GUIDE
================================================================================

6.1 INSTALLATION FROM SOURCE
-----------------------------

Step 1: Install Python 3.9+
----------------------------
Download from: https://www.python.org/downloads/
✓ Check "Add Python to PATH" during installation

Step 2: Clone or Download Project
----------------------------------
git clone https://github.com/yourusername/MeritAllocationSystem.git
cd MeritAllocationSystem

Step 3: Create Virtual Environment (Optional)
-----------------------------------------------
python -m venv venv
venv\Scripts\activate

Step 4: Install Dependencies
-----------------------------
pip install -r requirements.txt

requirements.txt content:
PyQt6==6.6.1
pandas==2.1.4
openpyxl==3.1.2
matplotlib==3.8.2
numpy==1.26.3

Step 5: Run Application
------------------------
python main.py

6.2 INSTALLATION FROM EXE
--------------------------
Step 1: Download the latest release
Step 2: Extract the ZIP file
Step 3: Run MeritAllocationSystem_TSMG.exe

6.3 BUILD EXE YOURSELF
-----------------------
pip install pyinstaller
pyinstaller --name "MeritAllocationSystem" --windowed --onefile ^
    --add-data "assets;assets" --add-data "database;database" main.py

================================================================================
7. USER MANUAL
================================================================================

7.1 FIRST TIME LOGIN
---------------------
Default Credentials:
Username: admin
Password: admin123

IMPORTANT: Change password immediately after first login!

7.2 MAIN DASHBOARD LAYOUT
--------------------------
┌─────────────────────────────────────────────────────────────────┐
│  [Logo]  ARTILLERY CENTRE [Logo] │
├─────────────────────────────────────────────────────────────────┤
│  👤 admin · ADMIN                                    🚪 Logout  │
├─────────────────────────────────────────────────────────────────┤
│  [📊 UNIT DISTRIBUTION]  [🔄 TRADE DISTRIBUTION]               │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│                    CONTENT AREA                                 │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘

7.3 UNIT DISTRIBUTION WORKFLOW
-------------------------------
Step 1: Click "📂 Load Student Excel"
       - Select Excel file with student data
       - Required columns: ID, Name, Department, Merit
       - Optional: FixedUnit, Height, Rank, Trade

Step 2: Click "📋 Load Unit Quota"
       - Select Excel file with quota data
       - Format: Unit, Rank, Count (LONG format)
       - Or: Unit, OPR, SVR, TA... (WIDE format)

Step 3: Click "⚙️ Run Allocation"
       - Algorithm processes the data
       - Results appear in tables

Step 4: Select Unit from dropdown
       - View unit details and members

Step 5: Click "💾 Export Excel"
       - Save results to Excel file

7.4 TRADE DISTRIBUTION WORKFLOW
--------------------------------
Step 1: Configure column mapping
       - ID, Name, Department, Merit, Fixed columns

Step 2: Load Student Excel

Step 3: Load Trade Quota Excel
       - Required columns: Trade, Total_Quota, Science_Quota, 
         Arts_Quota, Allowed_Departments

Step 4: Set Tolerance (default 0.05)

Step 5: Run Allocation

Step 6: Select Trade from dropdown

Step 7: Export Results

7.5 ADMIN PANEL
----------------
Access: Click "🔧 Admin" button (Admin users only)

Functions:
- Create new users (username, password, role)
- Change passwords for any user
- User roles: admin, user

7.6 LICENSE RENEWAL
--------------------
Step 1: Click "🔄 License" button
Step 2: Copy Machine Code
Step 3: Send Machine Code to Admin
Step 4: Receive Renewal Key from Admin
Step 5: Paste Renewal Key
Step 6: Click "Renew"

================================================================================
8. SECURITY FEATURES
================================================================================

8.1 PASSWORD SECURITY
----------------------
- Passwords stored as SHA-256 hash (not plain text)
- Example: "admin123" -> 
  "240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9"

8.2 LICENSE SECURITY
---------------------
- Machine Code based on Windows MachineGuid + MAC address
- HMAC-SHA256 signature for license validation
- Tamper detection logging

8.3 ACCESS CONTROL
-------------------
- Role-based access (Admin vs User)
- Admin-only features: Export with names, User management
- Login attempt limiting (5 attempts)

8.4 DATABASE SECURITY
----------------------
- SQLite database with local storage
- No external network calls
- Automatic backup system

================================================================================
9. TROUBLESHOOTING
================================================================================

9.1 COMMON ISSUES AND SOLUTIONS
--------------------------------

| Issue                          | Solution                                       |
|--------------------------------|------------------------------------------------|
| "No module named 'PyQt6'"      | pip install PyQt6                             |
| "No module named 'pandas'"     | pip install pandas                            |
| "Database error"               | Delete database/users.db and restart          |
| "Excel file missing columns"   | Check headers: ID, Name, Department, Merit    |
| "License expired"              | Contact admin for renewal key                 |
| "Login failed"                 | Check caps lock, run reset_password.py        |
| "Quota mismatch"               | Ensure quota total equals student count       |
| "Black screen/UI not showing"  | Check display scaling, set to 100%            |
| "Export fails"                 | Check file path, ensure write permission      |
| "Bangla text not showing"      | Install SutonnyMJ or SolaimanLipi font        |

9.2 RESET ADMIN PASSWORD
-------------------------
Run this script (reset_password.py):

import sqlite3
import hashlib

DB_PATH = "database/users.db"

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()
cursor.execute("UPDATE users SET password_hash=? WHERE username='admin'", 
               (hash_password("admin123"),))
conn.commit()
conn.close()
print("Admin password reset to 'admin123'")

9.3 VIEW DATABASE CONTENTS
---------------------------
Use SQLite browser or command line:
sqlite3 database/users.db
SELECT * FROM users;

================================================================================
10. DEVELOPER INFORMATION
================================================================================

10.1 PRIMARY DEVELOPER
-----------------------
Name: Md Abu Bokar Siddique
Rank: Sgt(RTD)
Education: BSM (Education)
Service No: xxxxx
Recruit Batches: 91st & 99th
Previous Position: Training Regiment, Artillery Centre, Army

Contact Information:
- Phone 1: +8801646236310
- Phone 2: +xxxxxxxxxxx
- Email: siddikjewell2@gmail.com

10.2 COMPANY
-------------
Name: RootTOP Limited
Address: House 263, Road 19, Mohakhali DOHS, Dhaka
Country: Bangladesh

10.3 DEVELOPMENT HISTORY
-------------------------
Original Concept: CI Cornel Hasinul Haque
Technical Guidance: Cornel Anwar
First Implementation: TSMG (Total Sum Multiple Great) method
First in Artillery Corps: Automated allocation system

================================================================================
11. LICENSE & SUPPORT
================================================================================

11.1 LICENSE TYPE
------------------
Proprietary Software - All rights reserved

License Features:
- 365-day validity period
- Machine-bound (specific computer)
- Includes free updates during license period
- Technical support included

11.2 SUPPORT CHANNELS
----------------------
| Channel        | Contact Information                          |
|----------------|----------------------------------------------|
| Email          | siddikjewell2@gmail.com                      |
| Phone          | 01646236310, xxxxxx                          |
| Response Time  | Within 24 hours                              |

11.3 SUPPORT SERVICES
----------------------
- Installation assistance
- Bug fixes during warranty period
- User training (on request)
- Custom modifications (quotation basis)

11.4 WARRANTY
--------------
- 6 months warranty on software defects
- Free bug fixes during warranty period
- Free minor updates

================================================================================
12. APPENDIX
================================================================================

12.1 SAMPLE EXCEL FORMATS
--------------------------

Student Excel Format:
| ID     | Name        | Department | Merit | FixedUnit | Rank |
|--------|-------------|------------|-------|-----------|------|
| 001    | Abdullah    | Science    | 95    | Unit A    | OPR  |
| 002    | Rahim       | Arts       | 88    |           | SVR  |

Unit Quota Format (LONG):
| Unit    | Rank | Count |
|---------|------|-------|
| Unit A  | OPR  | 5     |
| Unit A  | SVR  | 3     |
| Unit B  | OPR  | 4     |

Unit Quota Format (WIDE):
| Unit    | OPR | SVR | TA |
|---------|-----|-----|-----|
| Unit A  | 5   | 3   | 2   |
| Unit B  | 4   | 2   | 1   |

Trade Quota Format:
| Trade  | Total_Quota | Science_Quota | Arts_Quota | Allowed_Departments |
|--------|-------------|---------------|------------|---------------------|
| GNR    | 10          | 8             | 2          | SCIENCE_AND_OTHERS  |
| CLK    | 5           | 2             | 3          | ALL                 |

12.2 RANKS IN SYSTEM
--------------------
| Code | Full Name              |
|------|------------------------|
| OPR  | Operator               |
| SVR  | Supervisor             |
| TA   | Technical Assistant    |
| OCU  | Operator Cum Utility   |
| DMT  | Driver Motor Transport |
| GNR  | Gunner                 |
| COOK | Cook                   |
| CLK  | Clerk                  |

12.3 DEPARTMENT GROUPS
----------------------
| Group   | Detection Keywords                    |
|---------|---------------------------------------|
| SCIENCE | "science", "madrasa science"          |
| ARTS    | "arts", "commerce", "business", "madrasa arts" |
| OTHERS  | Any other department                  |

12.4 ALLOWED DEPARTMENTS VALUES
--------------------------------
| Value                 | Meaning                                   |
|-----------------------|-------------------------------------------|
| SCIENCE_ONLY          | Only SCIENCE students can get this trade  |
| OTHERS_ONLY           | Only NON-SCIENCE students can get this trade |
| SCIENCE_AND_OTHERS    | Any student can get this trade            |
| ALL / (empty)         | Any student can get this trade            |

================================================================================
13. VERSION HISTORY
================================================================================

Version 2.0.0 (Current Release)
--------------------------------
- Added Trade Distribution Module
- Added Bangla language support (Bijoy & Unicode)
- Added machine code-based licensing
- Added developer information panel
- Added logout button
- Improved UI with dark theme
- Added circular developer photo
- Added company information (RootTOP Limited)
- Added export options dialog
- Added quality reports with graphs
- Improved unit allocation algorithm
- Added auto-backup system

Version 1.0.0 (Legacy)
-----------------------
- Initial release
- Basic unit distribution
- Excel import/export
- User authentication

================================================================================
14. DISCLAIMER
================================================================================

This software is provided "AS IS" without warranty of any kind. The developer 
makes no representations or warranties regarding the accuracy, reliability, 
or completeness of the software.

The developer shall not be liable for any damages arising from the use or 
inability to use this software.

This software is intended for use by the Army Artillery Centre. Unauthorized distribution or modification is 
prohibited.

================================================================================
15. ACKNOWLEDGMENTS
================================================================================

Special thanks to:
- CI Cornel Hasinul Haque for original concept
- Cornel Anwar for technical guidance
- All officers and staff of Training Regiment
- Army Artillery Centre 

================================================================================
                    END OF DOCUMENTATION
================================================================================
