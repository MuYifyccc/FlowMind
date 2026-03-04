## 示例工作流：Hello LLM

- **节点**
  - `input` (type: `input`): 提供输入文本
  - `llm_summary` (type: `llm`): 调用 OpenAI 总结内容
  - `output` (type: `output`): 返回结果

- **结构（简化 JSON）**

```json
{
  "nodes": [
    { "key": "input", "type": "input", "config": {}, "position": { "x": 100, "y": 100 } },
    {
      "key": "llm_summary",
      "type": "llm",
      "config": {
        "provider": "openai",
        "model": "gpt-4.1-mini",
        "prompt_template": "请用一句话总结：{input}",
        "input_key": "input"
      },
      "position": { "x": 300, "y": 100 }
    }
  ],
  "edges": [
    { "source": "input", "target": "llm_summary" }
  ]
}
```

