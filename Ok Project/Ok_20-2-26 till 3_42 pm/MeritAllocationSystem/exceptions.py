from __future__ import annotations

class MeritAllocationError(Exception):
    """Base exception class"""
    pass


class DatabaseError(MeritAllocationError):
    """Database related errors"""
    def __init__(self, message: str, original_error: Exception = None):
        self.original_error = original_error
        super().__init__(f"Database Error: {message}")


class FileLoadError(MeritAllocationError):
    """File loading errors"""
    def __init__(self, filename: str, reason: str):
        self.filename = filename
        super().__init__(f"Cannot load {filename}: {reason}")


class QuotaMismatchError(MeritAllocationError):
    """Quota mismatch errors"""
    def __init__(self, expected: int, actual: int):
        self.expected = expected
        self.actual = actual
        super().__init__(
            f"Quota mismatch: Expected {expected} students, "
            f"but quota has {actual} seats"
        )


class AllocationError(MeritAllocationError):
    """Allocation algorithm errors"""
    def __init__(self, message: str, details: dict = None):
        self.details = details or {}
        super().__init__(f"Allocation failed: {message}")


class PermissionError(MeritAllocationError):
    """Permission related errors"""
    def __init__(self, user: str, required_role: str):
        self.user = user
        self.required_role = required_role
        super().__init__(
            f"User '{user}' needs '{required_role}' role for this action"
        )


class LicenseError(MeritAllocationError):
    """License related errors"""
    def __init__(self, reason: str, machine_code: str = None):
        self.machine_code = machine_code
        super().__init__(f"License Error: {reason}")


# ✅ নিরাপত্তা আপডেট: নতুন এক্সসেপশন
class SecurityError(MeritAllocationError):
    """Security related errors"""
    def __init__(self, reason: str):
        super().__init__(f"Security Error: {reason}")


class IntegrityError(MeritAllocationError):
    """Data integrity errors"""
    def __init__(self, reason: str):
        super().__init__(f"Integrity Error: {reason}")