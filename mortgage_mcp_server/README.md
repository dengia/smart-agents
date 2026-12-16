# Mortgage MCP Server

Minimal stdio MCP server exposing the mortgage API emulator as tools.


## Build MCP Server on macOS/Linux/WSL

```bash
# Build MCP
cd mortgage_mcp_server
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Build MCP Server on Windows (PowerShell)

```powershell
# Build MCP
cd mortgage_mcp_server
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
```

## Start API emulator before using MCP Server
See [the API emulator README](../mortgage_api_emulator/README.md).


> **Important:** The MCP server does not need to be started manually. The agent
> harness starts it as a stdio child process and communicates with it over
> stdin/stdout.
