from __future__ import annotations

import time
from typing import Any, Dict

import requests

from ..utils.config import get_settings
from .base import BaseNodeExecutor


class LLMNodeExecutor(BaseNodeExecutor):
    """
    支持多种 LLM 提供商的通用节点：
    - provider: openai / qwen / deepseek / ollama
    - model: 模型名称
    - temperature, top_p, system_prompt, prompt_template
    """

    def run(self, context: Dict[str, Any]) -> Any:
        provider = self.config.get("provider", "openai")
        retries = int(self.config.get("retries", 3))
        delay = float(self.config.get("retry_delay", 1.5))

        last_exc: Exception | None = None
        for _ in range(retries):
            try:
                if provider == "openai":
                    return self._call_openai(context)
                if provider == "qwen":
                    return self._call_qwen(context)
                if provider == "deepseek":
                    return self._call_deepseek(context)
                if provider == "ollama":
                    return self._call_ollama(context)
                raise ValueError(f"Unknown LLM provider: {provider}")
            except Exception as exc:  # noqa: BLE001
                last_exc = exc
                time.sleep(delay)

        raise last_exc or RuntimeError("LLM call failed with unknown error")

    def _build_prompt(self, context: Dict[str, Any]) -> str:
        template = self.config.get("prompt_template", "{input}")
        input_key = self.config.get("input_key", "input")
        return template.format(input=context.get(input_key))

    def _call_openai(self, context: Dict[str, Any]) -> Any:
        settings = get_settings()
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY not configured")

        model = self.config.get("model", "gpt-4.1-mini")
        temperature = float(self.config.get("temperature", 0.7))
        top_p = float(self.config.get("top_p", 0.9))
        system_prompt = self.config.get("system_prompt", "")
        user_prompt = self._build_prompt(context)

        headers = {
            "Authorization": f"Bearer {settings.openai_api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
            "top_p": top_p,
            "stream": False,
        }
        resp = requests.post(
            "https://api.openai.com/v1/chat/completions", headers=headers, json=payload, timeout=60
        )
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]

    def _call_qwen(self, context: Dict[str, Any]) -> Any:
        settings = get_settings()
        if not settings.dashscope_api_key:
            raise RuntimeError("DASHSCOPE_API_KEY not configured")
        # 简化版 HTTP 调用，可按需扩展为官方 SDK
        model = self.config.get("model", "qwen-plus")
        temperature = float(self.config.get("temperature", 0.7))
        top_p = float(self.config.get("top_p", 0.9))
        system_prompt = self.config.get("system_prompt", "")
        user_prompt = self._build_prompt(context)

        headers = {
            "Authorization": f"Bearer {settings.dashscope_api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "input": {
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ]
            },
            "parameters": {"temperature": temperature, "top_p": top_p},
        }
        resp = requests.post(
            "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation",
            headers=headers,
            json=payload,
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get("output", {}).get("text", "")

    def _call_deepseek(self, context: Dict[str, Any]) -> Any:
        settings = get_settings()
        if not settings.deepseek_api_key:
            raise RuntimeError("DEEPSEEK_API_KEY not configured")

        model = self.config.get("model", "deepseek-chat")
        temperature = float(self.config.get("temperature", 0.7))
        top_p = float(self.config.get("top_p", 0.9))
        system_prompt = self.config.get("system_prompt", "")
        user_prompt = self._build_prompt(context)

        headers = {
            "Authorization": f"Bearer {settings.deepseek_api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
            "top_p": top_p,
        }
        resp = requests.post(
            "https://api.deepseek.com/chat/completions",
            headers=headers,
            json=payload,
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]

    def _call_ollama(self, context: Dict[str, Any]) -> Any:
        settings = get_settings()
        base_url = settings.ollama_base_url or "http://localhost:11434"
        model = self.config.get("model", "llama3")
        system_prompt = self.config.get("system_prompt", "")
        user_prompt = self._build_prompt(context)

        payload = {
            "model": model,
            "prompt": f"{system_prompt}\n\n{user_prompt}" if system_prompt else user_prompt,
            "stream": False,
        }
        resp = requests.post(f"{base_url}/api/generate", json=payload, timeout=120)
        resp.raise_for_status()
        data = resp.json()
        return data.get("response", "")

