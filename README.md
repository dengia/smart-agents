# Smart Agents

The intention of this small research is to investigate, how we can have the best of both worlds: determinism from scripts/code and creativity with judgement from LLMs.

Here is an imaginary mortgage pre-check problem. With an agent, that has access to certain MCP server tools, we can provide warm feedback on all pre-check requests. It is just a slightly enhanced chat bot.
The agent typically consists of prose, essay-style instructions. That is fine for a quick start, but in real production systems we should only employ LLMs for judgement and reasoning on language and text (as the name Large Language Model implies), not numbers and calculations.
Besides this, we also want agents to be more predictable in certain circumstances; creativity is fine but not always. Mortgage pre-check is one such example.

We have two main agents here, naive and smart. The naive agent is where we normally start; all instructions are in text, provided as prose. We refer to the MCP server and tools in the prose and the rest is the agent's job; infer on tools, how to use them, place them in the right order, what are input parameters and so on.
The other agent is smart agent - that one also gets a prompt as a text (there is no other option indeed), with a synthetic tool, that wraps all the logic (order, parameters, etc.). Agent has much less to reason, is faster, more predictable and consumes fewer tokens. But such agents have disadvantages too: what happens when the underlying API with MCP server changes? Unfortunately such agent would fail, without a fallback mechanism. Script is static, agent has no visibility into original MCP tools, hence is stuck and fails. But we named the agent smart, so it hands over to its companion, third agent (subagent), named adapter agent. Its concern is to adapt the script to the latest changes in the MCP server (remember, agent only sees MCP Server, not the underlying API endpoints and that is correct and intended). After adapter agent does its job, it hands over back to smart agent who does its job.

Using this pattern we have the best of both worlds: creativity from LLMs and determinism from scripts.

## Prepare environment

First you need to prepare the API, see [the API emulator README](mortgage_api_emulator/README.md).

Second you need to prepare the MCP, see [the MCP Server README](mortgage_mcp_server/README.md).

Third you need to prepare the harness for mortgage agents, see [the mortgage agents README](mortgage_agents/README.md).

Fourth you need to prepare the mortgage script MCP, see [the mortgage script MCP README](mortgage_script_mcp/README.md).

## Run and test

Once environment is ready (see previous section), you are ready to do the experiment.

**Naive agent**
```bash
cd mortgage_agents
python harness.py --mode naive
Customer ID: CUST-002
You: Run a pre-check for buying 24 Oak Avenue for £350,000
```

You should see details about calling tools and final response with a bit of statistics, similar to this:
```bash
Agent: Your mortgage pre-check for the property ...
```

To exit type this:
```bash
You: bye
```

**Smart agent**
```bash
cd mortgage_agents
python harness.py --mode smart
Customer ID: CUST-002
You: Run a pre-check for buying 24 Oak Avenue for £350,000
```

You should see details about calling tools and final response with a bit of statistics, similar to this:
```bash
Agent: Your mortgage pre-check for the property ...
```

To exit type this:
```bash
You: bye
```

If you compare naive tokens vs smart tokens, the smart agent should spend roughly 3x fewer tokens (969 vs 2,811 in our run with `gpt-4o-mini`).

## Test the subagent
What happens when you change the API and MCP? Our script MCP stops working as it is static script, smart agent heavily relies on. Here is the trick - if the script fails smart agent falls back to the adapter agent, which has visibility into original MCP server and tools; that agent is capable of adjusting the static script to align it with the underlying tools, saves the script and then hands over to the smart agent again.
Let's see how we can imitate this situation.

Go into [API](mortgage_api_emulator/main.py), and replace all loan_amount with mortgage_amount.
> Save your changes.
> Restart API in terminal.

Go into [MCP](mortgage_mcp_server/main.py), and replace all loan_amount with mortgage_amount. 
> Save your changes.

Repeat test with naive and smart agent again. This time both should spend similar amount of tokens, because the adapter agent has to read the tool definitions and rewrite the script. But when the script is fixed, the smart agent is faster, cheaper and more predictable again.

To reset, revert the three changed files with `git checkout`.

## Known limits

This is experimental research, not production-grade code.

- The adapter agent overwrites `mortgage_precheck.py`. There is no syntax check, review step or backup before the script is replaced.
- Windows is untested. Before running the harness on Windows, change both Python paths in `mortgage_agents/config.yaml` from `.venv/bin/python` to `.venv/Scripts/python.exe`.
