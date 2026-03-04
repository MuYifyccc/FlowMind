import { Layout, Typography } from "antd";
import { FlowCanvas } from "./components/flow/FlowCanvas";

const { Header, Content } = Layout;

function App() {
  return (
    <Layout style={{ minHeight: "100vh" }}>
      <Header style={{ display: "flex", alignItems: "center" }}>
        <Typography.Title level={3} style={{ color: "#fff", margin: 0 }}>
          FlowMind · Workflow as Code, but Visual
        </Typography.Title>
      </Header>
      <Content style={{ padding: 16 }}>
        <FlowCanvas />
      </Content>
    </Layout>
  );
}

export default App;

