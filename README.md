
## AI 工单分诊与回复 Copilot

该仓库包含一个基于 agent 框架构建的小型 Gradio 应用。
它可以对客服工单进行分类，生成可编辑的回复草稿，只将人工确认后的结果存入 SQLite，并支持处理最多 50 行的 CSV 批量文件。

```bash
uv sync
cp .env.example .env  # 在 Windows 上，使用 copy .env.example .env
# 添加 OPENAI_API_KEY，并可选择修改 MODEL_ID
uv run python -m ticket_copilot.app
```

批量 CSV 文件必须包含以下列：

```csv
ticket_id,subject,content
T-1001,Unable to sign in,I reset my password but still cannot sign in.
T-1002,退款申请,我的订单重复扣款，请协助退款。
```

在不发起真实模型调用的情况下运行测试：

```bash
uv run python -m unittest discover -s tests
```



## 结构

```
scratch_agents/          # 最终包（完整覆盖至 CH10）
  types.py              # Message, ToolCall, ToolResult, Event, ContentItem
  context.py            # ExecutionContext, AgentResult, PendingToolCall, ToolConfirmation
  llm.py                # LlmRequest, LlmResponse, LlmClient
  agent.py              # Agent（ReAct 循环）
  rag.py                # Embeddings、chunking、vector search
  callbacks.py          # approval_callback, search_compressor
  planning.py           # Task, create_tasks, reflection
  skills.py             # SkillInfo, discover_skills, generate_skills_prompt
  transfer.py           # create_transfer_tool
  remote.py             # RemoteAgent（A2A）
  a2a_server.py         # MathAgentExecutor
  tools/                # 工具模块
  memory/               # Session、长期记忆、上下文优化
  workflows/            # Sequential、Parallel、Loop
  eval/                 # GAIA benchmark、评估提示词



## 安装设置

```bash
# 安装 uv（如果尚未安装）
curl -LsSf https://astral.sh/uv/install.sh | sh

# 安装依赖
uv sync

# 在 .env 中设置 API keys
cp .env.example .env
# 编辑 .env 并添加你的 API keys

'''

## API Keys

在项目根目录创建一个 `.env` 文件，并写入以下 keys：

```
OPENAI_API_KEY=sk-...          
ANTHROPIC_API_KEY=sk-ant-...   
TAVILY_API_KEY=tvly-...        网页搜索需要
E2B_API_KEY=e2b_...            代码执行需要
```

## AI 工单分诊与回复 Copilot

该仓库还包含一个基于 agent 框架构建的小型 Gradio 应用。
它可以对客服工单进行分类，生成可编辑的回复草稿，只将人工确认后的结果存入 SQLite，并支持处理最多 50 行的 CSV 批量文件。

```bash
uv sync
cp .env.example .env  # 在 Windows 上，使用 copy .env.example .env
# 添加 OPENAI_API_KEY，并可选择修改 MODEL_ID
uv run python -m ticket_copilot.app
```

批量 CSV 文件必须包含以下列：

```csv
ticket_id,subject,content
T-1001,Unable to sign in,I reset my password but still cannot sign in.
T-1002,退款申请,我的订单重复扣款，请协助退款。
```

在不发起真实模型调用的情况下运行测试：

```bash
uv run python -m unittest discover -s tests
```
