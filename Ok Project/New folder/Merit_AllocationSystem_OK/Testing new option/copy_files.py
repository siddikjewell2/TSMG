import os
import shutil
from datetime import datetime

# Source and destination paths
SOURCE_DIR = r"F:\TSMG\Deepseek\MeritAllocationSystem"
DEST_DIR = r"F:\TSMG\Deepseek\MeritAllocationSystem\All_Files_Backup"

# Create destination directory with timestamp
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
BACKUP_DIR = os.path.join(DEST_DIR, f"Backup_{timestamp}")

# Files to copy (all Python files)
FILES_TO_COPY = [
    # Root directory files
    "main.py",
    "config.py",
    "asset_loader.py",
    "bangla_render.py",
    "bijoy_converter.py",
    "font_manager.py",
    "deviation_rules.py",
    "reports.py",
    "constraints.py",
    "data_loader.py",
    "quota_loader.py",
    "allocator.py",
    "trade_allocator.py",
    "exporter.py",
    "dashboard.py",
    "main_dashboard.py",
    
    # Auth module
    "auth/__init__.py",
    "auth/users.py",
    "auth/login_window.py",
    
    # Dialogs module
    "dialogs/__init__.py",
    "dialogs/admin_panel.py",
    "dialogs/renewal_dialog.py",
    "dialogs/export_options_dialog.py",
    "dialogs/report_dialog.py",
    "dialogs/constraints_dialog.py",
    "dialogs/trade_distribution_window.py",
    
    # License module
    "license/__init__.py",
    "license/license_manager.py",
    "license/machine_id.py",
    "license/tamper_log.py",
    "license/admin_tool.py",
    
    # Additional modules
    "audit/audit_logger.py",
    "backup/backup_manager.py",
    "sync/sync_manager.py",
    
    # Army module
    "army/ranks.py",
    "army/trades.py",
    "army/units.py",
]

def create_directory_structure():
    """Create all necessary directories"""
    directories = [
        BACKUP_DIR,
        os.path.join(BACKUP_DIR, "auth"),
        os.path.join(BACKUP_DIR, "dialogs"),
        os.path.join(BACKUP_DIR, "license"),
        os.path.join(BACKUP_DIR, "audit"),
        os.path.join(BACKUP_DIR, "backup"),
        os.path.join(BACKUP_DIR, "sync"),
        os.path.join(BACKUP_DIR, "army"),
        os.path.join(BACKUP_DIR, "database"),
        os.path.join(BACKUP_DIR, "backups"),
        os.path.join(BACKUP_DIR, "assets"),
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ Created: {directory}")

def copy_files():
    """Copy all Python files to backup directory"""
    copied = 0
    failed = 0
    
    for file_path in FILES_TO_COPY:
        source = os.path.join(SOURCE_DIR, file_path)
        destination = os.path.join(BACKUP_DIR, file_path)
        
        # Create subdirectory if needed
        os.makedirs(os.path.dirname(destination), exist_ok=True)
        
        try:
            if os.path.exists(source):
                shutil.copy2(source, destination)
                print(f"✅ Copied: {file_path}")
                copied += 1
            else:
                print(f"❌ Not found: {file_path}")
                # Create empty file as placeholder
                with open(destination, 'w', encoding='utf-8') as f:
                    f.write(f"# {file_path} - File not found in source\n")
                failed += 1
        except Exception as e:
            print(f"❌ Error copying {file_path}: {e}")
            failed += 1
    
    return copied, failed

def copy_assets():
    """Copy asset files if they exist"""
    asset_files = ["one.png", "two.png", "three.png", "Developer Photo.png"]
    copied = 0
    
    for asset in asset_files:
        source = os.path.join(SOURCE_DIR, "assets", asset)
        destination = os.path.join(BACKUP_DIR, "assets", asset)
        
        if os.path.exists(source):
            try:
                shutil.copy2(source, destination)
                print(f"✅ Copied asset: {asset}")
                copied += 1
            except Exception as e:
                print(f"❌ Error copying asset {asset}: {e}")
        else:
            print(f"⚠️ Asset not found: {asset}")
    
    return copied

def create_readme():
    """Create README file with information"""
    readme_path = os.path.join(BACKUP_DIR, "README.txt")
    
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write("="*60 + "\n")
        f.write("MERIT ALLOCATION SYSTEM - COMPLETE BACKUP\n")
        f.write("="*60 + "\n\n")
        f.write(f"Backup Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Source Directory: {SOURCE_DIR}\n")
        f.write(f"Backup Directory: {BACKUP_DIR}\n\n")
        
        f.write("PROJECT STRUCTURE:\n")
        f.write("-"*40 + "\n")
        f.write("MeritAllocationSystem/\n")
        f.write("├── main.py\n")
        f.write("├── config.py\n")
        f.write("├── asset_loader.py\n")
        f.write("├── bangla_render.py\n")
        f.write("├── bijoy_converter.py\n")
        f.write("├── font_manager.py\n")
        f.write("├── deviation_rules.py\n")
        f.write("├── reports.py\n")
        f.write("├── constraints.py\n")
        f.write("├── data_loader.py\n")
        f.write("├── quota_loader.py\n")
        f.write("├── allocator.py\n")
        f.write("├── trade_allocator.py\n")
        f.write("├── exporter.py\n")
        f.write("├── dashboard.py\n")
        f.write("├── main_dashboard.py\n")
        f.write("├── auth/\n")
        f.write("├── dialogs/\n")
        f.write("├── license/\n")
        f.write("├── audit/\n")
        f.write("├── backup/\n")
        f.write("├── sync/\n")
        f.write("├── army/\n")
        f.write("├── database/\n")
        f.write("├── backups/\n")
        f.write("└── assets/\n")
    
    print(f"✅ Created README.txt")

def create_zip():
    """Create ZIP archive of all files"""
    import zipfile
    
    zip_filename = os.path.join(DEST_DIR, f"MeritAllocationSystem_Backup_{timestamp}.zip")
    
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(BACKUP_DIR):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, BACKUP_DIR)
                zipf.write(file_path, arcname)
    
    print(f"✅ Created ZIP: {zip_filename}")
    return zip_filename

def main():
    """Main function to copy all files"""
    print("\n" + "="*60)
    print("MERIT ALLOCATION SYSTEM - FILE BACKUP UTILITY")
    print("="*60 + "\n")
    
    print(f"Source: {SOURCE_DIR}")
    print(f"Destination: {BACKUP_DIR}\n")
    
    # Create directory structure
    print("Creating directory structure...")
    create_directory_structure()
    print()
    
    # Copy Python files
    print("Copying Python files...")
    copied, failed = copy_files()
    print(f"\n✅ Files copied: {copied}")
    print(f"❌ Files failed/missing: {failed}")
    print()
    
    # Copy assets
    print("Copying assets...")
    assets_copied = copy_assets()
    print(f"✅ Assets copied: {assets_copied}")
    print()
    
    # Create README
    create_readme()
    print()
    
    # Create ZIP
    zip_file = create_zip()
    print()
    
    print("="*60)
    print("BACKUP COMPLETED SUCCESSFULLY!")
    print("="*60)
    print(f"\nBackup Location: {BACKUP_DIR}")
    print(f"ZIP Archive: {zip_file}")
    print("\nYou can now copy these files to another location.")

if __name__ == "__main__":
    main()