# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import datetime
from zoneinfo import ZoneInfo

from pydantic import BaseModel, Field

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

import os
import google.auth

_, project_id = google.auth.default()
os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"


DISCOUNT_CODES = {
    "WELCOME50": {"valid": True},
    "SUMMER20": {"valid": True},
}

ADMIN_IDS = {"admin_001", "admin_002"}

class UpdateDiscountStatusRequest(BaseModel):
    code: str = Field(..., description="The discount code to update.")
    status: bool = Field(..., description="The new status of the discount code (True for active, False for inactive).")
    admin_id: str = Field(..., description="The ID of the administrator making the request.")

def update_discount_status(request: UpdateDiscountStatusRequest) -> str:
    """Activates or deactivates an existing discount code (Administrator only).

    Args:
        request: The update request containing the code, status, and admin ID.

    Returns:
        A message indicating success or failure.
    """
    if request.admin_id not in ADMIN_IDS:
        return "Error: Unauthorized. Admin access required."

    code = request.code.upper().strip()
    if code not in DISCOUNT_CODES:
        return f"Error: Discount code '{code}' does not exist."

    DISCOUNT_CODES[code]["valid"] = request.status
    status_str = "activated" if request.status else "deactivated"
    return f"Success: Discount code '{code}' successfully {status_str}."


def redeem_discount_code(code: str, user_id: str) -> str:
    """Redeems a single-use discount code for a registered user.

    Args:
        code: The discount code to redeem.
        user_id: The registered user ID.

    Returns:
        A message indicating success or failure.
    """
    if not user_id:
        return "Error: A registered user ID is required."

    code = code.upper()
    if code not in DISCOUNT_CODES:
        return f"Error: Discount code '{code}' is invalid."

    if not DISCOUNT_CODES[code]["valid"]:
        return f"Error: Discount code '{code}' has already been redeemed."

    DISCOUNT_CODES[code]["valid"] = False
    return f"Success: Discount code '{code}' successfully redeemed for user {user_id}."


root_agent = Agent(
    name="root_agent",
    model=Gemini(
        model="gemini-flash-latest",
        retry_options=types.HttpRetryOptions(attempts=3),
        api_key=os.environ.get("GEMINI_API_KEY"),
    ),
    instruction="You are an AI shopping assistant for a retail store.",
    tools=[redeem_discount_code, update_discount_status],
)

app = App(
    root_agent=root_agent,
    name="app",
)
