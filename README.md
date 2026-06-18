cat > README.md << 'READMEOF'
# Python AI Agent — Tool Use with Claude

A general-purpose AI agent built from scratch using Anthropic's Claude API and native tool use. This is a personal learning project to understand how agentic loops work under the hood, without relying on frameworks like LangChain.

## What it does

The agent runs a ReAct loop (Reason → Act → Observe → Repeat) and can autonomously decide when and how to use its tools to answer a question or complete a task.

### Available tools

| Tool | Description |
|------|-------------|
| `buscar_web` | Web search via Tavily API |
| `ejecutar_python` | Executes Python code in an isolated subprocess |
| `guardar_nota` | Saves output to a local markdown file |
| `leer_pdf` | Extracts and reads text from local PDF files |

## How the agent loop works
User input
    |
    v
Call Claude API (with tools)
    |
    +-- stop_reason: tool_use  ->  Execute tool  ->  Return result  ->  Loop
    |
    +-- stop_reason: end_turn  ->  Return final answer to user

    Project structure
    agente-ia/
├── agent.py        # ReAct loop and tool definitions
├── tools.py        # Tool implementations + dispatcher
├── main.py         # CLI entry point
└── test_conexion.py  # API connection test

Setup
Requirements: Python 3.12+, macOS/Linux

git clone https://github.com/daniastu-ops/python-ai-agent.git
cd python-ai-agent
python3.12 -m venv venv
source venv/bin/activate
pip install anthropic python-dotenv tavily-python pymupdf

Create a .env file:

ANTHROPIC_API_KEY=sk-ant-...
TAVILY_KEY=tvly-...

Run
python main.py
What I learned

How Claude native tool use works at the API level (no frameworks)
The ReAct pattern: how a model reasons, acts, observes, and iterates
Why stop_reason drives the loop (tool_use vs end_turn)
How to build a tool dispatcher and pass results back into the conversation history

Stack

Anthropic Claude API — claude-sonnet-4-6
Tavily — web search optimized for AI agents
PyMuPDF — PDF text extraction
Python 3.12 — no agent frameworks, vanilla API calls

Next steps

 Add memory between sessions
 Add more tools (email, calendar, Azure Cost Management API)
 Build a FinOps-specialized version

 

