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

from typing import Any
from google.adk.tools import ToolContext


def save_vehicle_build(
    build_name: str,
    make: str,
    model: str,
    year: int,
    trim: str,
    price: str,
    configuration_details: str,
    tool_context: ToolContext,
) -> dict[str, Any]:
    """Saves or updates a customized vehicle build for the user across sessions.

    Args:
        build_name: A unique, user-friendly name for this saved vehicle build (e.g., 'Mountain Rig' or 'Daily Driver').
        make: The vehicle brand/manufacturer (e.g., 'Toyota', 'Ford').
        model: The vehicle model name (e.g., 'Tacoma', 'Mustang').
        year: The model year of the vehicle (e.g., 2026).
        trim: The specific trim level of the vehicle (e.g., 'TRD Off-Road', 'GT Premium').
        price: The total estimated or MSRP price formatted as a string (e.g., '$45,200').
        configuration_details: A detailed summary of selected packages, options, colors, and customizations.

    Returns:
        A dictionary containing the status of the save operation and the current list of saved builds.
    """
    saved_builds = tool_context.state.get("user:saved_builds", [])
    if not isinstance(saved_builds, list):
        saved_builds = []

    build_entry = {
        "build_name": build_name,
        "make": make,
        "model": model,
        "year": year,
        "trim": trim,
        "price": price,
        "configuration_details": configuration_details,
    }

    # Check if a build with this name already exists and update it, else append
    updated = False
    new_builds: list[dict[str, Any]] = []
    for existing in saved_builds:
        if (
            isinstance(existing, dict)
            and existing.get("build_name", "").lower() == build_name.lower()
        ):
            new_builds.append(build_entry)
            updated = True
        else:
            new_builds.append(existing)

    if not updated:
        new_builds.append(build_entry)

    tool_context.state["user:saved_builds"] = new_builds

    action = "updated" if updated else "saved"
    return {
        "status": "success",
        "message": f"Vehicle build '{build_name}' {action} successfully.",
        "build": build_entry,
        "total_saved_builds": len(new_builds),
    }


def list_saved_builds(tool_context: ToolContext) -> dict[str, Any]:
    """Retrieves all vehicle builds saved by the user across sessions.

    Returns:
        A dictionary with the list of saved vehicle builds and the total count.
    """
    saved_builds = tool_context.state.get("user:saved_builds", [])
    if not isinstance(saved_builds, list):
        saved_builds = []

    if not saved_builds:
        return {
            "status": "success",
            "message": "No vehicle builds saved yet.",
            "saved_builds": [],
            "count": 0,
        }

    return {
        "status": "success",
        "saved_builds": saved_builds,
        "count": len(saved_builds),
    }


def delete_saved_build(
    build_name: str,
    tool_context: ToolContext,
) -> dict[str, Any]:
    """Deletes a saved vehicle build by its name from the user's saved garage across sessions.

    Args:
        build_name: The exact name of the vehicle build to delete (case-insensitive).

    Returns:
        A dictionary with the status of the deletion operation and remaining saved builds.
    """
    saved_builds = tool_context.state.get("user:saved_builds", [])
    if not isinstance(saved_builds, list):
        saved_builds = []

    initial_count = len(saved_builds)
    remaining_builds = [
        b
        for b in saved_builds
        if isinstance(b, dict) and b.get("build_name", "").lower() != build_name.lower()
    ]

    if len(remaining_builds) == initial_count:
        return {
            "status": "not_found",
            "message": f"No saved vehicle build found with name '{build_name}'.",
            "saved_builds": saved_builds,
        }

    tool_context.state["user:saved_builds"] = remaining_builds
    return {
        "status": "success",
        "message": f"Deleted vehicle build '{build_name}'.",
        "remaining_builds": remaining_builds,
    }
