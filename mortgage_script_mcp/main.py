import os
import importlib.util
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.server.fastmcp import FastMCP

ROOT = Path(__file__).parent
VENV_PYTHON = Path("Scripts", "python.exe") if os.name == "nt" else Path("bin", "python")
MORTGAGE_MCP_PYTHON = (
    ROOT.parent / "mortgage_mcp_server" / ".venv" / VENV_PYTHON
)
MORTGAGE_MCP_MAIN = (
    ROOT.parent / "mortgage_mcp_server" / "main.py"
).resolve()

mcp = FastMCP("mortgage-script-mcp")


@mcp.tool()
async def mortgage_precheck(
    customer_id: str,
    property_address: str,
    mortgage_amount: float,
) -> dict:
    script_path = ROOT / "mortgage_precheck.py"
    spec = importlib.util.spec_from_file_location("mortgage_precheck", script_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    server = StdioServerParameters(
        command=str(MORTGAGE_MCP_PYTHON),
        args=[str(MORTGAGE_MCP_MAIN)],
        cwd=str(MORTGAGE_MCP_MAIN.parent),
    )

    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            return await module.run_mortgage_precheck(
                session,
                customer_id,
                property_address,
                mortgage_amount,
            )


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
