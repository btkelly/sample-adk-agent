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

from typing import Any, Optional
from google.adk.tools import ToolContext
from pydantic import BaseModel, Field


class GarageOperationResponse(BaseModel):
    """Schema for single vehicle build save and delete operations."""
    status: str = Field(description="Operation status: 'success' or 'not_found'")
    error_code: Optional[str] = Field(default=None, description="Error code if operation failed")
    message: str = Field(description="Summary of the operation outcome")
    build: Optional[dict[str, Any]] = Field(default=None, description="The saved or affected vehicle build dictionary")
    total_saved_builds: Optional[int] = Field(default=None, description="Current total count of saved builds")
    available_build_names: Optional[list[str]] = Field(default=None, description="Existing build names in garage when not found")
    recovery_instruction: Optional[str] = Field(default=None, description="Deterministic instructions for the agent on how to recover or assist the user")


class GarageListResponse(BaseModel):
    """Schema for listing all saved vehicle builds."""
    status: str = Field(description="Operation status: 'success'")
    message: Optional[str] = Field(default=None, description="Summary message")
    saved_builds: list[dict[str, Any]] = Field(description="List of saved vehicle build dictionaries")
    count: int = Field(description="Total number of builds stored in the garage")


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
        A dictionary matching GarageOperationResponse containing the status and updated build list.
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
    response_model = GarageOperationResponse(
        status="success",
        message=f"Vehicle build '{build_name}' {action} successfully.",
        build=build_entry,
        total_saved_builds=len(new_builds),
    )
    return response_model.model_dump(exclude_none=True)


def list_saved_builds(tool_context: ToolContext) -> dict[str, Any]:
    """Retrieves all vehicle builds saved by the user across sessions.

    Returns:
        A dictionary matching GarageListResponse with the list of saved vehicle builds and total count.
    """
    saved_builds = tool_context.state.get("user:saved_builds", [])
    if not isinstance(saved_builds, list):
        saved_builds = []

    if not saved_builds:
        response_model = GarageListResponse(
            status="success",
            message="No vehicle builds saved yet.",
            saved_builds=[],
            count=0,
        )
        return response_model.model_dump(exclude_none=True)

    response_model = GarageListResponse(
        status="success",
        saved_builds=saved_builds,
        count=len(saved_builds),
    )
    return response_model.model_dump(exclude_none=True)


def delete_saved_build(
    build_name: str,
    tool_context: ToolContext,
) -> dict[str, Any]:
    """Deletes a saved vehicle build by its name from the user's saved garage across sessions.

    Args:
        build_name: The exact name of the vehicle build to delete (case-insensitive).

    Returns:
        A dictionary matching GarageOperationResponse with deletion outcome and remaining builds.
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
        existing_names = [b.get("build_name") for b in saved_builds if isinstance(b, dict) and b.get("build_name")]
        response_model = GarageOperationResponse(
            status="not_found",
            error_code="BUILD_NAME_NOT_FOUND",
            message=f"No saved vehicle build found with name '{build_name}'.",
            available_build_names=existing_names,
            recovery_instruction=(
                f"The exact build name '{build_name}' does not exist in the garage. "
                f"Please inspect `available_build_names` ({existing_names}) and politely ask the user "
                "if they meant one of those existing builds before attempting another deletion, "
                "or list all saved builds for clarification."
            ),
        )
        return response_model.model_dump(exclude_none=True)

    tool_context.state["user:saved_builds"] = remaining_builds
    response_model = GarageOperationResponse(
        status="success",
        message=f"Deleted vehicle build '{build_name}'.",
        total_saved_builds=len(remaining_builds),
    )
    return response_model.model_dump(exclude_none=True)
