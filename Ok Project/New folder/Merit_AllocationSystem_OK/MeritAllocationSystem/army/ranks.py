from __future__ import annotations
from enum import Enum

class ArmyRank(Enum):
    # Other Ranks (OR)
    SOLDIER = "সিপাই"
    LANCE_CORPORAL = "ল্যান্স কর্পোরাল"
    CORPORAL = "কর্পোরাল"
    SERGEANT = "সার্জেন্ট"
    
    # Junior Commissioned Officers (JCO)
    COMPANY_QUARTER_MASTER_HAVILDAR = "কোম্পানি কোয়ার্টার মাস্টার হাবিলদার"
    COMPANY_HAVILDAR_MAJOR = "কোম্পানি হাবিলদার মেজর"
    BATTALION_QUARTER_MASTER_HAVILDAR = "ব্যাটালিয়ন কোয়ার্টার মাস্টার হাবিলদার"
    BATTALION_HAVILDAR_MAJOR = "ব্যাটালিয়ন হাবিলদার মেজর"
    
    # Commissioned Officers (CO)
    SECOND_LIEUTENANT = "সেকেন্ড লেফটেন্যান্ট"
    LIEUTENANT = "লেফটেন্যান্ট"
    CAPTAIN = "ক্যাপ্টেন"
    MAJOR = "মেজর"
    LIEUTENANT_COLONEL = "লেফটেন্যান্ট কর্নেল"
    COLONEL = "কর্নেল"
    BRIGADIER = "ব্রিগেডিয়ার"
    MAJOR_GENERAL = "মেজর জেনারেল"
    LIEUTENANT_GENERAL = "লেফটেন্যান্ট জেনারেল"
    GENERAL = "জেনারেল"

    @classmethod
    def get_all_ranks(cls) -> list:
        return [{"value": rank.name, "label": rank.value} for rank in cls]