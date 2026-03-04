from __future__ import annotations

from typing import Dict, Type

from .base import BaseNodeExecutor
from .llm_node import LLMNodeExecutor
from .logic_node import ConditionNodeExecutor, ForEachNodeExecutor
from .tool_node import ToolNodeExecutor


_REGISTRY: Dict[str, Type[BaseNodeExecutor]] = {
    "llm": LLMNodeExecutor,
    "tool": ToolNodeExecutor,
    "condition": ConditionNodeExecutor,
    "for_each": ForEachNodeExecutor,
}


def get_node_executor(node_type: str) -> Type[BaseNodeExecutor]:
    if node_type not in _REGISTRY:
        raise KeyError(f"Unsupported node type: {node_type}")
    return _REGISTRY[node_type]


def register_node_executor(node_type: str, executor_cls: Type[BaseNodeExecutor]) -> None:
    _REGISTRY[node_type] = executor_cls
