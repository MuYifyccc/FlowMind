import React, { useCallback } from "react";
import ReactFlow, {
  Background,
  Controls,
  MiniMap,
  addEdge,
  Connection,
  Edge,
  Node
} from "reactflow";
import "reactflow/dist/style.css";
import { useFlow } from "../../hooks/useFlow";

export const FlowCanvas: React.FC = () => {
  const { nodes, setNodes, edges, setEdges, onSave } = useFlow();

  const onConnect = useCallback(
    (connection: Connection) => setEdges((eds) => addEdge(connection, eds)),
    [setEdges]
  );

  return (
    <div style={{ height: "calc(100vh - 80px)" }}>
      <ReactFlow
        nodes={nodes as Node[]}
        edges={edges as Edge[]}
        onNodesChange={setNodes}
        onEdgesChange={setEdges}
        onConnect={onConnect}
        fitView
      >
        <Background />
        <MiniMap />
        <Controls />
      </ReactFlow>
      <div style={{ marginTop: 8, textAlign: "right" }}>
        <button onClick={onSave}>保存工作流 JSON</button>
      </div>
    </div>
  );
};

