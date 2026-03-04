## 节点类型一览

- **llm 节点 (`type: "llm"`)**
  - 支持 provider: `openai` / `qwen` / `deepseek` / `ollama`
  - 关键配置: `model`, `temperature`, `top_p`, `system_prompt`, `prompt_template`, `input_key`

- **tool 节点 (`type: "tool"`)**
  - `tool_type: "http_request"`: 通过 HTTP 调用外部服务
  - `tool_type: "python_code"`: 在沙箱中执行 Python 代码片段
  - `tool_type: "regex_extract"`: 使用正则从文本中提取信息
  - `tool_type: "time_now"`: 获取当前时间字符串
  - 自定义工具: 通过 `register_tool(name, func)` 注册

- **condition 节点 (`type: "condition"`)**
  - 通过 `condition_key` 从上下文中读取布尔值，返回 true/false 分支结果

- **for_each 节点 (`type: "for_each"`)**
  - 遍历 `iterable_key` 指向的列表，生成结果列表（简化版 FOR 循环）

后续可扩展并行 Fork/Join、输出节点等高级能力。

