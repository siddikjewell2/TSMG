from __future__ import annotations
from enum import Enum
from typing import Dict, List, Set

class Role(Enum):
    SOLDIER = "soldier"              # সেনা সদস্য
    LANCE_CORPORAL = "lance_corporal" # ল্যান্স কর্পোরাল
    CORPORAL = "corporal"             # কর্পোরাল
    SERGEANT = "sergeant"             # সার্জেন্ট
    PLATOON_COMMANDER = "platoon_cdr" # প্লাটুন কমান্ডার
    COMPANY_COMMANDER = "company_cdr" # কোম্পানি কমান্ডার
    ADJUTANT = "adjutant"             # অ্যাডজুট্যান্ট
    ADMIN = "admin"                    # অ্যাডমিন

# Permission definitions
PERMISSIONS: Dict[Role, Set[str]] = {
    Role.SOLDIER: {
        "view_own", "update_own"
    },
    Role.LANCE_CORPORAL: {
        "view_own", "update_own", "view_squad"
    },
    Role.CORPORAL: {
        "view_own", "update_own", "view_squad", "update_squad"
    },
    Role.SERGEANT: {
        "view_own", "update_own", "view_platoon", "update_platoon"
    },
    Role.PLATOON_COMMANDER: {
        "view_platoon", "update_platoon", "approve", "export_platoon"
    },
    Role.COMPANY_COMMANDER: {
        "view_company", "update_company", "approve_all", "export_company"
    },
    Role.ADJUTANT: {
        "view_all", "update_all", "export_all", "manage_users"
    },
    Role.ADMIN: {
        "full_access", "manage_roles", "system_config"
    }
}

def has_permission(user_role: Role, permission: str) -> bool:
    """Check if user has specific permission"""
    if user_role == Role.ADMIN:
        return True
    return permission in PERMISSIONS.get(user_role, set())

def get_all_roles() -> List[Dict]:
    """Get all roles for dropdown"""
    return [
        {"value": role.value, "label": role.name.replace("_", " ").title()}
        for role in Role
    ]