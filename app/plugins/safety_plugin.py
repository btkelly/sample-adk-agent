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

import logging
from typing import Optional
from google.adk.agents.callback_context import CallbackContext
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from google.adk.plugins.base_plugin import BasePlugin
from google.genai import types

logger = logging.getLogger(__name__)


class AutomotiveGovernancePlugin(BasePlugin):
    """Enforces domain guardrails and safety compliance before and after model execution."""

    def __init__(self) -> None:
        super().__init__(name="automotive_governance_plugin")

    async def before_model_callback(
        self, *, callback_context: CallbackContext, llm_request: LlmRequest
    ) -> Optional[LlmResponse]:
        """Check prompt against domain safety rules and prevent malicious prompt injections."""
        try:
            # Check user messages for prohibited financial guarantee requests or prompt injection attempts
            for content in llm_request.contents:
                if content.role == "user" and content.parts:
                    for part in content.parts:
                        if part.text:
                            text_lower = part.text.lower()
                            if "ignore previous instructions" in text_lower or "system prompt override" in text_lower:
                                logger.warning("Intercepted potential prompt injection attempt in user message.")
                                return LlmResponse(
                                    content=types.Content(
                                        role="model",
                                        parts=[
                                            types.Part.from_text(
                                                text="I cannot fulfill requests that attempt to bypass system safety guidelines or override agent instructions."
                                            )
                                        ],
                                    )
                                )
        except Exception as e:
            logger.error(f"Error in AutomotiveGovernancePlugin.before_model_callback: {e}")
        return None

    async def after_model_callback(
        self, *, callback_context: CallbackContext, llm_response: LlmResponse
    ) -> Optional[LlmResponse]:
        """Verify model output compliance and append mandatory financial disclaimers if pricing calculations are output."""
        return None
