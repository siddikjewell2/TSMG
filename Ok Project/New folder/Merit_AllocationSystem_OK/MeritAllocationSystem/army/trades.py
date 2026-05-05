from __future__ import annotations
from enum import Enum

class ArmyTrade(Enum):
    # Artillery Trades
    GUNNER = "গানার"
    SIGNALER = "সিগন্যালার"
    DRIVER = "ড্রাইভার"
    COOK = "কুকার"
    CLERK = "ক্লার্ক"
    STORE_KEEPER = "স্টোর কিপার"
    MEDIC = "মেডিক"
    OPERATOR = "অপারেটর"
    MECHANIC = "মেকানিক"
    SURVEYOR = "সার্ভেয়ার"
    
    # Support Trades
    ELECTRICIAN = "ইলেকট্রিশিয়ান"
    FITTER = "ফিটার"
    CARPENTER = "কাঠমিস্ত্রী"
    PAINTER = "পেইন্টার"
    MASON = "মিস্ত্রী"
    
    @classmethod
    def get_all_trades(cls) -> list:
        return [{"value": trade.name, "label": trade.value} for trade in cls]
    
    @classmethod
    def get_artillery_trades(cls) -> list:
        """Get only artillery-specific trades"""
        artillery = [cls.GUNNER, cls.SIGNALER, cls.DRIVER, cls.SURVEYOR]
        return [{"value": t.name, "label": t.value} for t in artillery]