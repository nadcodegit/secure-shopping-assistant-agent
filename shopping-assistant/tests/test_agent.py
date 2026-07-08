import pytest
from unittest.mock import patch

with patch('google.auth.default', return_value=(None, "mock-project-id")):
    from app.agent import (
        redeem_discount_code,
        DISCOUNT_CODES,
    )

@pytest.fixture(autouse=True)
def reset_discount_codes():
    # Store original state
    original_state = {k: v.copy() for k, v in DISCOUNT_CODES.items()}
    yield
    # Restore original state
    DISCOUNT_CODES.clear()
    DISCOUNT_CODES.update(original_state)

def test_redeem_discount_code_success():
    DISCOUNT_CODES["WELCOME50"]["valid"] = True
    result = redeem_discount_code("welcome50", "user_123")
    assert result == "Success: Discount code 'WELCOME50' successfully redeemed for user user_123."
    assert DISCOUNT_CODES["WELCOME50"]["valid"] is False

def test_redeem_discount_code_missing_user_id():
    result = redeem_discount_code("WELCOME50", "")
    assert result == "Error: A registered user ID is required."
    assert DISCOUNT_CODES["WELCOME50"]["valid"] is True # verify no change to state

def test_redeem_discount_code_invalid_code():
    result = redeem_discount_code("FAKECODE", "user_123")
    assert result == "Error: Discount code 'FAKECODE' is invalid."

def test_redeem_discount_code_already_redeemed():
    DISCOUNT_CODES["SUMMER20"]["valid"] = False
    result = redeem_discount_code("SUMMER20", "user_123")
    assert result == "Error: Discount code 'SUMMER20' has already been redeemed."
