from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any, Callable, Dict

import requests

from .base import BaseNodeExecutor


_CUSTOM_TOOLS: dict[str, Callable[[dict], Any]] = {}


def register_tool(name: str, func: Callable[[dict], Any]) -> None:
    _CUSTOM_TOOLS[name] = func


class ToolNodeExecutor(BaseNodeExecutor):
    """
    内置工具：
    - http_request
    - python_code
    - regex_extract
    - time_now
    以及用户自定义工具
    """

    def run(self, context: Dict[str, Any]) -> Any:
        tool_type = self.config.get("tool_type")
        if tool_type == "http_request":
            return self._http_request(context)
        if tool_type == "python_code":
            return self._python_code(context)
        if tool_type == "regex_extract":
            return self._regex_extract(context)
        if tool_type == "time_now":
            return self._time_now()

        if tool_type in _CUSTOM_TOOLS:
            return _CUSTOM_TOOLS[tool_type](context)

        raise ValueError(f"Unknown tool_type: {tool_type}")

    def _http_request(self, context: Dict[str, Any]) -> Any:
        method = self.config.get("method", "GET").upper()
        url = self.config["url"]
        headers = self.config.get("headers") or {}
        body_key = self.config.get("body_key")
        json_body = context.get(body_key) if body_key else None

        resp = requests.request(
            method=method,
            url=url,
            headers=headers,
            json=json_body,
            timeout=int(self.config.get("timeout", 30)),
        )
        resp.raise_for_status()
        if self.config.get("as_text"):
            return resp.text
        return resp.json()

    def _python_code(self, context: Dict[str, Any]) -> Any:
        code = self.config.get("code", "")
        local_ctx: dict[str, Any] = {"context": context, "result": None}
        # 非完全安全沙箱，仅用于 PoC，需要在生产中加强隔离
        exec(code, {}, local_ctx)  # noqa: S102
        return local_ctx.get("result")

    def _regex_extract(self, context: Dict[str, Any]) -> Any:
        pattern = self.config["pattern"]
        input_key = self.config.get("input_key", "input")
        text = str(context.get(input_key, ""))
        match = re.search(pattern, text)
        if not match:
            return None
        if match.groups():
            return match.group(1)
        return match.group(0)

    def _time_now(self) -> Any:
        fmt = self.config.get("format", "%Y-%m-%dT%H:%M:%SZ")
        return datetime.now(timezone.utc).strftime(fmt)

