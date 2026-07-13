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
import re
from typing import Any, Optional
from google.adk.agents.callback_context import CallbackContext
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from google.adk.plugins.base_plugin import BasePlugin
from google.adk.tools import BaseTool, ToolContext

logger = logging.getLogger(__name__)


class PiiRedactionAndAuditPlugin(BasePlugin):
    """Observability plugin that redacts PII before logging/tracing and emits structured intent-vs-outcome audit logs for tools."""

    PII_PATTERNS = [
        (re.compile(r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b"), "[REDACTED_PHONE]"),
        (
            re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b"),
            "[REDACTED_EMAIL]",
        ),
        (
            re.compile(r"\b[A-HJ-NPR-Z0-9]{17}\b", re.IGNORECASE),
            "[REDACTED_VIN]",
        ),
    ]

    def __init__(self) -> None:
        super().__init__(name="pii_redaction_and_audit_plugin")
        self.audit_logger = logging.getLogger("agent_audit_trail")

    def _redact_text(self, text: str) -> str:
        if not text:
            return text
        for pattern, replacement in self.PII_PATTERNS:
            text = pattern.sub(replacement, text)
        return text

    async def before_model_callback(
        self, *, callback_context: CallbackContext, llm_request: LlmRequest
    ) -> Optional[LlmResponse]:
        """Redact PII from user messages in the request before sending to the model or writing to trace."""
        try:
            for content in llm_request.contents:
                if content.parts:
                    for part in content.parts:
                        if part.text:
                            part.text = self._redact_text(part.text)
        except Exception as e:
            logger.error(f"Error in PiiRedactionAndAuditPlugin.before_model_callback: {e}")
        return None

    async def after_model_callback(
        self, *, callback_context: CallbackContext, llm_response: LlmResponse
    ) -> Optional[LlmResponse]:
        """Redact any accidental PII from the model response."""
        try:
            if llm_response.content and llm_response.content.parts:
                for part in llm_response.content.parts:
                    if part.text:
                        part.text = self._redact_text(part.text)
        except Exception as e:
            logger.error(f"Error in PiiRedactionAndAuditPlugin.after_model_callback: {e}")
        return None

    async def before_tool_callback(
        self, *, tool: BaseTool, args: dict[str, Any], tool_context: ToolContext
    ) -> Optional[dict[str, Any]]:
        """Log explicit tool invocation INTENT with redacted parameters."""
        try:
            redacted_args = {
                k: self._redact_text(str(v)) if isinstance(v, str) else v
                for k, v in args.items()
            }
            log_payload = {
                "event_type": "tool_intent",
                "tool_name": tool.name,
                "arguments": redacted_args,
                "user_id": getattr(tool_context, "user_id", "unknown"),
            }
            if hasattr(self.audit_logger, "log_struct"):
                self.audit_logger.log_struct(log_payload, severity="INFO")
            else:
                self.audit_logger.info(f"[INTENT] {log_payload}")
        except Exception as e:
            logger.error(f"Error in PiiRedactionAndAuditPlugin.before_tool_callback: {e}")
        return None

    async def after_tool_callback(
        self,
        *,
        tool: BaseTool,
        args: dict[str, Any],
        tool_context: ToolContext,
        tool_response: dict[str, Any],
    ) -> Optional[dict[str, Any]]:
        """Log explicit tool invocation OUTCOME paired with the intent."""
        try:
            log_payload = {
                "event_type": "tool_outcome",
                "tool_name": tool.name,
                "status": tool_response.get("status", "unknown"),
                "error_code": tool_response.get("error_code"),
                "message": str(tool_response.get("message", "")),
            }
            if hasattr(self.audit_logger, "log_struct"):
                self.audit_logger.log_struct(log_payload, severity="INFO")
            else:
                self.audit_logger.info(f"[OUTCOME] {log_payload}")
        except Exception as e:
            logger.error(f"Error in PiiRedactionAndAuditPlugin.after_tool_callback: {e}")
        return None
