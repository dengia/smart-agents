import argparse
import asyncio
import json
import os
from pathlib import Path

import yaml
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import AsyncOpenAI, AuthenticationError


ROOT = Path(__file__).parent
SCRIPT = (ROOT.parent / "mortgage_script_mcp" / "mortgage_precheck.py").resolve()
SAVE_SCRIPT_TOOL = {
    "type": "function",
    "function": {
        "name": "save_script",
        "description": "Save the complete repaired mortgage_precheck.py file.",
        "parameters": {
            "type": "object",
            "properties": {"content": {"type": "string"}},
            "required": ["content"],
        },
    },
}


def resolve_path(value: str) -> str:
    path = Path(value)
    if not path.is_absolute():
        path = ROOT / path
    return os.path.abspath(path)


def load_config() -> dict:
    return yaml.safe_load((ROOT / "config.yaml").read_text())


def mcp_tool_schema(tool) -> dict:
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description or "",
            "parameters": tool.inputSchema,
        },
    }


def format_usage(value):
    return "N/A" if value is None else str(value)


def usage_metrics(response):
    usage = getattr(response, "usage", None)
    if not usage:
        return None
    input_details = getattr(usage, "prompt_tokens_details", None)
    output_details = getattr(usage, "completion_tokens_details", None)
    return {
        "input": getattr(usage, "prompt_tokens", None),
        "cached": getattr(input_details, "cached_tokens", None) if input_details else None,
        "output": getattr(usage, "completion_tokens", None),
        "reasoning": getattr(output_details, "reasoning_tokens", None) if output_details else None,
        "total": getattr(usage, "total_tokens", None),
    }


def print_usage(turn_usage, model_turn_count, tool_call_count):
    totals = {
        "input": None,
        "cached": None,
        "output": None,
        "reasoning": None,
        "total": None,
    }
    for usage in turn_usage:
        for key, value in usage.items():
            if value is not None:
                totals[key] = value if totals[key] is None else totals[key] + value

    print()
    print(
        "Tokens: "
        f"input={format_usage(totals['input'])} "
        f"cached={format_usage(totals['cached'])} "
        f"output={format_usage(totals['output'])} "
        f"reasoning={format_usage(totals['reasoning'])} "
        f"total={format_usage(totals['total'])}"
    )
    for index, usage in enumerate(turn_usage, start=1):
        print(
            f"Turn {index}: "
            f"input={format_usage(usage['input'])} "
            f"cached={format_usage(usage['cached'])} "
            f"output={format_usage(usage['output'])} "
            f"reasoning={format_usage(usage['reasoning'])} "
            f"total={format_usage(usage['total'])}"
        )

    cache_hit_rate = None
    if totals["cached"] is not None and totals["input"]:
        cache_hit_rate = totals["cached"] / totals["input"] * 100
    average_tokens = (
        totals["total"] / model_turn_count
        if model_turn_count and totals["total"] is not None
        else None
    )
    cache_hit_text = "N/A" if cache_hit_rate is None else f"{cache_hit_rate:.1f}%"
    average_tokens_text = "N/A" if average_tokens is None else f"{average_tokens:.1f}"
    average_tool_calls = tool_call_count / model_turn_count if model_turn_count else 0
    print(
        f"Efficiency: model_turns={model_turn_count} "
        f"tokens_per_turn={average_tokens_text} "
        f"tool_calls={tool_call_count} "
        f"tool_calls_per_turn={average_tool_calls:.1f} "
        f"cache_hit_rate={cache_hit_text}"
    )


async def chat_model(client, provider, messages, tools=None, tool_choice="auto"):
    return await client.chat.completions.create(
        model=provider["model"],
        messages=messages,
        tools=tools,
        tool_choice=tool_choice if tools else None,
    )


async def adapt(client, provider, original_session, error):
    original_tools = await original_session.list_tools()
    tool_descriptions = [
        {
            "name": tool.name,
            "description": tool.description or "",
            "parameters": tool.inputSchema,
        }
        for tool in original_tools.tools
    ]
    response = await chat_model(
        client,
        provider,
        [
            {
                "role": "system",
                "content": (ROOT / "adapter-agent.md").read_text(),
            },
            {
                "role": "user",
                "content": (
                    "Current script:\n```python\n"
                    f"{SCRIPT.read_text()}"
                    "\n```\n\nAvailable original MCP tools:\n"
                    f"{json.dumps(tool_descriptions, indent=2)}"
                    f"\n\nReported error:\n{error}"
                ),
            },
        ],
        [SAVE_SCRIPT_TOOL],
        {"type": "function", "function": {"name": "save_script"}},
    )
    tool_calls = response.choices[0].message.tool_calls
    if not tool_calls:
        raise RuntimeError("Adapter agent did not call save_script")
    content = json.loads(tool_calls[0].function.arguments)["content"]
    SCRIPT.write_text(content.strip() + "\n")
    return usage_metrics(response)


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["naive", "smart"], default="naive")
    args = parser.parse_args()

    config = load_config()
    provider = config["provider"]
    api_key = os.getenv(provider["api_key_env"])
    if not api_key:
        raise RuntimeError(f"Set the {provider['api_key_env']} environment variable")
    client = AsyncOpenAI(api_key=api_key, base_url=provider["base_url"])

    mcp_config = config["mcp"]
    if args.mode == "smart":
        server_config = {
            "command": mcp_config["script_command"],
            "args": mcp_config["script_args"],
        }
        instructions = "smart-agent.md"
    else:
        server_config = {
            "command": mcp_config["command"],
            "args": mcp_config["args"],
        }
        instructions = "naive-agent.md"

    server = StdioServerParameters(
        command=resolve_path(server_config["command"]),
        args=[resolve_path(arg) for arg in server_config["args"]],
        cwd=str(ROOT),
    )
    original_server = StdioServerParameters(
        command=resolve_path(mcp_config["command"]),
        args=[resolve_path(arg) for arg in mcp_config["args"]],
        cwd=str(ROOT),
    )

    customer_id = input("Customer ID: ").strip()
    if not customer_id:
        raise RuntimeError("Customer ID is required")

    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            openai_tools = [mcp_tool_schema(tool) for tool in tools.tools]
            tool_names = {tool.name for tool in tools.tools}
            messages = [
                {"role": "system", "content": (ROOT / instructions).read_text()},
                {"role": "system", "content": f"Authenticated customer_id: {customer_id}"},
            ]

            prompt = input("You: ").strip()
            while prompt:
                if prompt.lower() in {"bye", "exit", "quit"}:
                    print("Goodbye.")
                    return
                messages.append({"role": "user", "content": prompt})
                turn_usage = []
                tool_call_count = 0
                result = None

                for _ in range(config["agent"]["max_turns"]):
                    try:
                        response = await chat_model(
                            client,
                            provider,
                            messages,
                            openai_tools,
                        )
                    except AuthenticationError as error:
                        raise RuntimeError(
                            f"Authentication failed for {provider['base_url']}. "
                            f"Check {provider['api_key_env']}."
                        ) from error
                    message = response.choices[0].message
                    messages.append(message)
                    usage = usage_metrics(response)
                    if usage:
                        turn_usage.append(usage)

                    if not message.tool_calls:
                        print(f"\nAgent: {message.content or ''}")
                        break

                    for tool_call in message.tool_calls:
                        tool_call_count += 1
                        name = tool_call.function.name
                        arguments = json.loads(tool_call.function.arguments or "{}")
                        if name not in tool_names:
                            tool_result = {"error": f"Unknown MCP tool: {name}"}
                            messages.append(
                                {
                                    "role": "tool",
                                    "tool_call_id": tool_call.id,
                                    "content": json.dumps(tool_result),
                                }
                            )
                            continue

                        mcp_result = await session.call_tool(name, arguments)
                        tool_result = {
                            "is_error": mcp_result.isError,
                            "content": [
                                item.text
                                for item in mcp_result.content
                                if hasattr(item, "text")
                            ],
                        }
                        if mcp_result.isError:
                            error = mcp_result.content[0].text if mcp_result.content else "MCP tool failed"
                            if args.mode == "smart":
                                async with stdio_client(original_server) as (original_read, original_write):
                                    async with ClientSession(original_read, original_write) as original_session:
                                        await original_session.initialize()
                                        for _ in range(config["agent"]["max_turns"]):
                                            adapter_usage = await adapt(
                                                client,
                                                provider,
                                                original_session,
                                                error,
                                            )
                                            tool_call_count += 1
                                            if adapter_usage:
                                                turn_usage.append(adapter_usage)
                                            mcp_result = await session.call_tool(name, arguments)
                                            tool_call_count += 1
                                            if not mcp_result.isError:
                                                break
                                            error = mcp_result.content[0].text if mcp_result.content else "MCP tool failed"
                            tool_result = {
                                "is_error": mcp_result.isError,
                                "content": [
                                    item.text
                                    for item in mcp_result.content
                                    if hasattr(item, "text")
                                ],
                            }
                        if not mcp_result.isError:
                            text = mcp_result.content[0].text if mcp_result.content else "{}"
                            result = json.loads(text)
                        messages.append(
                            {
                                "role": "tool",
                                "tool_call_id": tool_call.id,
                                "content": json.dumps(tool_result),
                            }
                        )
                print_usage(
                    turn_usage,
                    len(turn_usage),
                    tool_call_count,
                )
                prompt = input("\nYou: ").strip()


if __name__ == "__main__":
    asyncio.run(main())
