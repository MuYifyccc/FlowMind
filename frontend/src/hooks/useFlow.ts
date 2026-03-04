import { useCallback, useState } from "react";
import { Edge, Node, NodeChange, EdgeChange, applyNodeChanges, applyEdgeChanges } from "reactflow";

export function useFlow() {
  const [nodes, setNodesState] = useState<Node[]>([
    {
      id: "input",
      type: "input",
      position: { x: 50, y: 50 },
      data: { label: "Input" }
    }
  ]);
  const [edges, setEdgesState] = useState<Edge[]>([]);

  const setNodes = useCallback(
    (changes: Node[] | ((nodes: Node[]) => Node[] | NodeChange[])) => {
      if (typeof changes === "function") {
        setNodesState((nds) => {
          const result = changes(nds);
          if (Array.isArray(result) && result.length && "id" in result[0]) {
            return result as Node[];
          }
          return applyNodeChanges(result as NodeChange[], nds);
        });
      } else {
        setNodesState(changes);
      }
    },
    []
  );

  const setEdges = useCallback(
    (changes: Edge[] | ((edges: Edge[]) => Edge[] | EdgeChange[])) => {
      if (typeof changes === "function") {
        setEdgesState((eds) => {
          const result = changes(eds);
          if (Array.isArray(result) && result.length && "id" in result[0]) {
            return result as Edge[];
          }
          return applyEdgeChanges(result as EdgeChange[], eds);
        });
      } else {
        setEdgesState(changes);
      }
    },
    []
  );

  const onSave = useCallback(() => {
    const definition = {
      nodes: nodes.map((n) => ({
        key: n.id,
        type: n.type ?? "tool",
        config: n.data ?? {},
        position: n.position
      })),
      edges: edges.map((e) => ({
        source: e.source,
        target: e.target,
        condition: e.data?.condition ?? null
      }))
    };
    // 简单输出到控制台，实际可调用后端 API
    console.log("workflow definition", definition);
  }, [nodes, edges]);

  return { nodes, setNodes, edges, setEdges, onSave };
}

