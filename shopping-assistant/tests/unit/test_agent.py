import pytest
from unittest.mock import patch

with patch('google.auth.default', return_value=(None, "mock-project-id")):
    from app.agent import (
        update_discount_status,
        UpdateDiscountStatusRequest,
        DISCOUNT_CODES,
    )

def test_update_discount_status_authorized_active():
    DISCOUNT_CODES["WELCOME50"]["valid"] = False
    req = UpdateDiscountStatusRequest(code="welcome50", status=True, admin_id="admin_001")
    result = update_discount_status(req)
    assert result == "Success: Discount code 'WELCOME50' successfully activated."
    assert DISCOUNT_CODES["WELCOME50"]["valid"] is True

def test_update_discount_status_authorized_inactive():
    DISCOUNT_CODES["SUMMER20"]["valid"] = True
    req = UpdateDiscountStatusRequest(code="SUMMER20", status=False, admin_id="admin_002")
    result = update_discount_status(req)
    assert result == "Success: Discount code 'SUMMER20' successfully deactivated."
    assert DISCOUNT_CODES["SUMMER20"]["valid"] is False

def test_update_discount_status_unauthorized():
    req = UpdateDiscountStatusRequest(code="WELCOME50", status=True, admin_id="user_123")
    result = update_discount_status(req)
    assert result == "Error: Unauthorized. Admin access required."

def test_update_discount_status_non_existent():
    req = UpdateDiscountStatusRequest(code="INVALID_CODE", status=True, admin_id="admin_001")
    result = update_discount_status(req)
    assert result == "Error: Discount code 'INVALID_CODE' does not exist."
