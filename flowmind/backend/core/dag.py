from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Dict, List, Set


@dataclass
class NodeDef:
    key: str
    type: str
    config: dict
    position: dict


@dataclass
class EdgeDef:
    source: str
    target: str
    condition: dict | None = None


@dataclass
class WorkflowDAG:
    nodes: Dict[str, NodeDef]
    edges: List[EdgeDef]
    adjacency: Dict[str, List[EdgeDef]]
    indegree: Dict[str, int]


def build_dag(definition: dict) -> WorkflowDAG:
    nodes = {
        n["key"]: NodeDef(
            key=n["key"],
            type=n["type"],
            config=n.get("config", {}),
            position=n.get("position", {}),
        )
        for n in definition.get("nodes", [])
    }
    edges: list[EdgeDef] = [
        EdgeDef(
            source=e["source"],
            target=e["target"],
            condition=e.get("condition"),
        )
        for e in definition.get("edges", [])
    ]

    adjacency: dict[str, list[EdgeDef]] = defaultdict(list)
    indegree: dict[str, int] = {key: 0 for key in nodes.keys()}

    for e in edges:
        adjacency[e.source].append(e)
        indegree[e.target] = indegree.get(e.target, 0) + 1

    return WorkflowDAG(nodes=nodes, edges=edges, adjacency=adjacency, indegree=indegree)


def topological_sort(dag: WorkflowDAG) -> List[str]:
    indegree = dict(dag.indegree)
    queue: deque[str] = deque([k for k, v in indegree.items() if v == 0])
    order: list[str] = []

    while queue:
        node = queue.popleft()
        order.append(node)
        for e in dag.adjacency.get(node, []):
            indegree[e.target] -= 1
            if indegree[e.target] == 0:
                queue.append(e.target)

    if len(order) != len(dag.nodes):
        raise ValueError("Workflow graph has cycles, not a valid DAG")

    return order
