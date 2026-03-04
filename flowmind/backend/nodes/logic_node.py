from __future__ import annotations

from typing import Any, Dict

from .base import BaseNodeExecutor


class ConditionNodeExecutor(BaseNodeExecutor):
    """
    IF/ELSE 条件节点：
    - condition_key: 从 context 中读取布尔值的 key
    - true_output / false_output: 直接输出，或写入 context 供后续边的 condition 使用
    """

    def run(self, context: Dict[str, Any]) -> Any:
        key = self.config.get("condition_key", "condition")
        value = bool(context.get(key))
        if value:
            return self.config.get("true_output", True)
        return self.config.get("false_output", False)


class ForEachNodeExecutor(BaseNodeExecutor):
    """
    FOR 循环节点（串行执行）：
    - iterable_key: context 中的列表 key
    - item_key: 循环体中当前元素写入的 key
    - body: 简化版，在本节点内部直接做 map 逻辑
    """

    def run(self, context: Dict[str, Any]) -> Any:
        iterable_key = self.config.get("iterable_key", "items")
        item_key = self.config.get("item_key", "item")
        items = context.get(iterable_key, []) or []
        results: list[Any] = []
        for item in items:
            new_ctx = dict(context)
            new_ctx[item_key] = item
            # 简化：只做占位 map，不再嵌套调用 DAG
            results.append(new_ctx[item_key])
        return results

