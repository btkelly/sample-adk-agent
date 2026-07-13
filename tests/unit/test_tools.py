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

from unittest.mock import MagicMock
from google.adk.tools import ToolContext

from app.tools import delete_saved_build, list_saved_builds, save_vehicle_build


def test_save_and_list_vehicle_build() -> None:
    """Test saving and listing vehicle builds using ToolContext."""
    mock_context = MagicMock(spec=ToolContext)
    mock_context.state = {}

    # Initial list should be empty
    res_list = list_saved_builds(tool_context=mock_context)
    assert res_list["status"] == "success"
    assert res_list["count"] == 0
    assert res_list["saved_builds"] == []

    # Save a build
    res_save = save_vehicle_build(
        build_name="Mountain Rig",
        make="Toyota",
        model="Tacoma",
        year=2026,
        trim="TRD Off-Road",
        price="$45,200",
        configuration_details="Premium Package, 4WD",
        tool_context=mock_context,
    )
    assert res_save["status"] == "success"
    assert res_save["total_saved_builds"] == 1
    assert mock_context.state["user:saved_builds"][0]["build_name"] == "Mountain Rig"

    # List again
    res_list_after = list_saved_builds(tool_context=mock_context)
    assert res_list_after["count"] == 1
    assert res_list_after["saved_builds"][0]["make"] == "Toyota"


def test_update_existing_vehicle_build() -> None:
    """Test updating a vehicle build when saving with the same build_name."""
    mock_context = MagicMock(spec=ToolContext)
    mock_context.state = {
        "user:saved_builds": [
            {
                "build_name": "Mountain Rig",
                "make": "Toyota",
                "model": "Tacoma",
                "year": 2026,
                "trim": "TRD Off-Road",
                "price": "$45,200",
                "configuration_details": "Premium Package",
            }
        ]
    }

    # Update with new price and details
    res_save = save_vehicle_build(
        build_name="mountain rig",  # case-insensitive match
        make="Toyota",
        model="Tacoma",
        year=2026,
        trim="TRD Off-Road",
        price="$47,000",
        configuration_details="Premium Package, 4WD, Sunroof",
        tool_context=mock_context,
    )
    assert res_save["status"] == "success"
    assert "updated" in res_save["message"]
    assert len(mock_context.state["user:saved_builds"]) == 1
    assert mock_context.state["user:saved_builds"][0]["price"] == "$47,000"


def test_delete_vehicle_build() -> None:
    """Test deleting a saved vehicle build and verifying explicit recovery instructions."""
    mock_context = MagicMock(spec=ToolContext)
    mock_context.state = {
        "user:saved_builds": [
            {"build_name": "Rig 1", "make": "Toyota"},
            {"build_name": "Rig 2", "make": "Ford"},
        ]
    }

    # Delete non-existent build
    res_not_found = delete_saved_build("Rig 3", tool_context=mock_context)
    assert res_not_found["status"] == "not_found"
    assert res_not_found["error_code"] == "BUILD_NAME_NOT_FOUND"
    assert "Rig 1" in res_not_found["available_build_names"]
    assert "recovery_instruction" in res_not_found
    assert len(mock_context.state["user:saved_builds"]) == 2

    # Delete existing build
    res_del = delete_saved_build("rig 1", tool_context=mock_context)
    assert res_del["status"] == "success"
    assert len(mock_context.state["user:saved_builds"]) == 1
    assert mock_context.state["user:saved_builds"][0]["build_name"] == "Rig 2"
