from __future__ import annotations

class ArmyUnit:
    """Bangladesh Army Unit Structure"""
    
    # Artillery Regiments
    ARTILLERY_REGIMENTS = [
        "১ ফিল্ড রেজিমেন্ট আর্টিলারি",
        "২ ফিল্ড রেজিমেন্ট আর্টিলারি",
        "৩ ফিল্ড রেজিমেন্ট আর্টিলারি",
        "৪ ফিল্ড রেজিমেন্ট আর্টিলারি",
        "৫ ফিল্ড রেজিমেন্ট আর্টিলারি",
        "৬ ফিল্ড রেজিমেন্ট আর্টিলারি",
        "৭ ফিল্ড রেজিমেন্ট আর্টিলারি",
        "৮ ফিল্ড রেজিমেন্ট আর্টিলারি",
        "৯ ফিল্ড রেজিমেন্ট আর্টিলারি",
        "১০ ফিল্ড রেজিমেন্ট আর্টিলারি",
    ]
    
    # Training Units
    TRAINING_UNITS = [
        "আর্টিলারি সেন্টার অ্যান্ড স্কুল",
        "স্কুল অফ আর্টিলারি",
        "আর্টিলারি ট্যাকটিক্স স্কুল",
        "গানারি ট্রেনিং ব্যাটালিয়ন",
    ]
    
    @classmethod
    def get_all_units(cls) -> list:
        return cls.ARTILLERY_REGIMENTS + cls.TRAINING_UNITS
    
    @classmethod
    def get_training_units(cls) -> list:
        return cls.TRAINING_UNITS