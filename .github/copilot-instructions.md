# Copilot instructions

Research demo: a naive agent, a smart agent and an adapter agent run the same
mortgage pre-check. This is experimental code, not production code.

## Layout

| Folder | What it is |
|---|---|
| `mortgage_api_emulator/` | FastAPI emulator of the mortgage API. Data comes from `storage.yaml`. |
| `mortgage_mcp_server/` | Stdio MCP server exposing the API as six tools. |
| `mortgage_script_mcp/` | Stdio MCP server exposing one tool, `mortgage_precheck`, which runs `mortgage_precheck.py`. |
| `mortgage_agents/` | The harness (`harness.py`), the three agent prompts and `config.yaml`. |

Call chain in smart mode:

    harness -> mortgage_script_mcp -> mortgage_precheck.py -> mortgage_mcp_server -> API emulator

## Build and run

- Each folder has its own `.venv`. Set it up with `python -m venv .venv` and `pip install -e .` inside that folder.
- Start the API first: `uvicorn main:app --reload` in `mortgage_api_emulator/`.
- Do not start the MCP servers by hand. The harness starts them as stdio child processes, using the paths in `mortgage_agents/config.yaml`.
- Run the harness from `mortgage_agents/`: `python harness.py --mode naive` or `--mode smart`.
- The harness needs the API key variable named in `config.yaml` (`OPENROUTER_API_KEY` by default).

## Rules for changes

- `mortgage_precheck.py` talks only to the MCP tools. Do not add direct REST calls to it.
- Keep the signature `run_mortgage_precheck(session, customer_id, property_address, mortgage_amount)`.
- The adapter agent overwrites `mortgage_precheck.py` at runtime through the `save_script` tool. Treat a changed script after a test run as expected, not as a bug.
- The API and the MCP server use `loan_amount` on purpose. The README test renames it to `mortgage_amount` to break the script. Do not rename it as a cleanup.
- Agent behaviour lives in the three prompt files (`naive-agent.md`, `smart-agent.md`, `adapter-agent.md`), not in `harness.py`.
- Do not add dependencies or frameworks. Each folder lists its own in `pyproject.toml`.
