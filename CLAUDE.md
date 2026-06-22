# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A from-scratch general-purpose AI agent built directly on Anthropic's Claude API and native tool use — deliberately **no frameworks** (no LangChain). It's a learning project to understand the agentic ReAct loop at the API level. Code identifiers and comments are in Spanish; keep new code consistent with that.

## Commands

```bash
source venv/bin/activate          # activate the virtualenv (required first)
python main.py                    # run the interactive agent CLI (type 'salir' to quit)
python test_conexion.py           # smoke-test the Anthropic API connection

# First-time setup
python3.12 -m venv venv
pip install anthropic python-dotenv tavily-python pymupdf
```

There is no test suite, linter, or build step. `test_conexion.py` is a single connectivity check, not a unit test.

`.env` (gitignored, required) must define:
```
ANTHROPIC_API_KEY=sk-ant-...
TAVILY_KEY=tvly-...
```

## Architecture

Three-file flow: `main.py` (CLI loop) → `agent.py` (ReAct loop + tool schemas) → `tools.py` (implementations + dispatcher).

The core is the **ReAct loop** in `agent.py:run_agent`. It is driven entirely by `stop_reason`:
- `tool_use` → execute every `tool_use` block in the response, append the assistant turn and a `user` turn carrying the `tool_result`s, then loop again.
- `end_turn` → extract and return the final text.

The two-way contract between the layers is what matters:
- **Tool schemas** (`TOOLS` in `agent.py`) are what the model *sees* — name, description, JSON input_schema. The model picks tools based on these descriptions alone.
- **Tool implementations** (`tools.py`) are the real functions. `ejecutar_herramienta(nombre, parametros)` is the dispatcher that maps a tool name to its function via `**parametros`.

**Adding a tool requires editing both files in sync:** add the schema to `TOOLS` in `agent.py` *and* a branch in `ejecutar_herramienta` plus the function in `tools.py`. The parameter names in the schema's `properties` must exactly match the Python function's keyword arguments (they're passed as `**parametros`). Every tool function returns a `str` that becomes the `tool_result` content. Convention: prefix error returns with `"ERROR..."` so the model can react to failures in-loop.

Existing tools: `buscar_web` (Tavily search), `ejecutar_python` (runs code in an isolated subprocess, 15s timeout), `guardar_nota` (writes into `notas/`, which is gitignored), `leer_pdf` (PyMuPDF text extraction).

`SYSTEM_PROMPT` in `agent.py` instructs the agent to chain multi-step tasks autonomously without asking permission.

## Notes

- Model is hardcoded as `claude-sonnet-4-6` in both `agent.py` and `test_conexion.py`.
- `ejecutar_herramienta` currently has a duplicated `leer_pdf` branch (the second is dead code) — harmless but safe to remove.
