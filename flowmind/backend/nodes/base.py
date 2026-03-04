from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseNodeExecutor(ABC):
    def __init__(self, config: Dict[str, Any]) -> None:
        self.config = config

    @abstractmethod
    def run(self, context: Dict[str, Any]) -> Any:  # noqa: D401
        """Execute node logic with given context."""

