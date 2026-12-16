# Mortgage Script MCP

Exposes `mortgage_precheck` as one stdio MCP tool.

The tool calls the original mortgage MCP server, which calls the API emulator.

```text
Harness
  -> mortgage_script_mcp
  -> mortgage_precheck script
  -> mortgage_mcp_server
  -> mortgage API emulator
```

## macOS/Linux/WSL

```bash
cd mortgage_script_mcp
python -m venv .venv
source .venv/bin/activate
pip install -e .
.venv/bin/mortgage-script-mcp
```

## Windows (PowerShell)

```powershell
cd mortgage_script_mcp
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
.venv\Scripts\mortgage-script-mcp.exe
```
