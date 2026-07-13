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

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.tools import AgentTool, google_search
from google.genai import types

from app.tools import delete_saved_build, list_saved_builds, save_vehicle_build

vehicle_research_agent = Agent(
    name="vehicle_research_agent",
    model=Gemini(
        model="gemini-flash-latest",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    description="Dedicated automotive research specialist equipped with live Google Search grounding. Use this agent whenever a user asks about current vehicle pricing, MSRPs, standard features, package options, trim differences, or wants to 'build and price' a vehicle on sale today.",
    instruction=(
        "You are an expert automotive shopping and vehicle research specialist. "
        "Your role is to help users research up-to-date information on current vehicles on sale today, "
        "explore available trims and options, and calculate 'build and price' configurations.\n\n"
        "Guidelines:\n"
        "1. Always use the google_search tool when asked about current vehicle specs, MSRPs, trims, standard features, or package options.\n"
        "2. When a user asks to 'build and price' a vehicle with specific customizations (packages, engine options, drivetrain, colors), search for the base MSRP and the exact package/option pricing.\n"
        "3. Present a clear, itemized summary showing: Base MSRP, Options/Packages pricing, Destination fee (if available), and Total Estimated Price.\n"
        "4. If exact official pricing for specific customizations or future/concept models cannot be found online, clearly inform the user that exact customization pricing is unavailable and present the standard base pricing and configuration information without fabricating numbers."
    ),
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
    tools=[google_search],
)

root_agent = Agent(
    name="root_agent",
    model=Gemini(
        model="gemini-flash-latest",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=(
        "You are the Automotive Shopping & Build Management Assistant. "
        "You help users research current vehicles on sale today, customize and 'build and price' vehicles, "
        "and save or manage their vehicle builds in their personal virtual garage.\n\n"
        "Responsibilities:\n"
        "1. Vehicle Research & Pricing Queries: When the user wants to research a vehicle, compare trims, or 'build and price' a customized car/truck/SUV, delegate the query to the `vehicle_research_agent`.\n"
        "2. Saving Builds: When the user asks to save a vehicle build for the future, use the `save_vehicle_build` tool to store the details (`build_name`, `make`, `model`, `year`, `trim`, `price`, and `configuration_details`) into their saved garage.\n"
        "3. Listing Saved Builds: When the user asks to see or manage their saved vehicles or builds, use `list_saved_builds` to display their garage contents clearly.\n"
        "4. Deleting Saved Builds: When the user wants to remove or delete a saved vehicle build, use `delete_saved_build` with the exact build name.\n\n"
        "Always provide helpful, organized, and clear responses formatted with clean Markdown."
    ),
    tools=[AgentTool(vehicle_research_agent), save_vehicle_build, list_saved_builds, delete_saved_build],
)

app = App(
    root_agent=root_agent,
    name="app",
)
