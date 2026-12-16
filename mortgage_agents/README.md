# Mortgage Agents

Agent instructions are in `naive-agent.md`, `smart-agent.md` and `adapter-agent.md`.

## Configure

Edit `config.yaml` to select a model provider.

| Provider | `base_url` | API key environment variable |
|---|---|---|
| OpenRouter (active) | `https://openrouter.ai/api/v1` | `OPENROUTER_API_KEY` |
| OpenAI (commented example) | `https://api.openai.com/v1` | `OPENAI_API_KEY` |
| Anthropic-compatible gateway | Provider-provided OpenAI-compatible URL | Provider-provided key variable |

Set `api_key_env` to the environment variable containing the selected provider key.

## Build and run on macOS/Linux/WSL

```bash
# Build harness
cd mortgage_agents
python -m venv .venv
source .venv/bin/activate
pip install -e .
export OPENROUTER_API_KEY="your-key"

# Run harness with naive agent
python harness.py --mode naive
# Run harness with smart agent
python harness.py --mode smart
```

## Build and run on Windows (PowerShell)

```powershell
# Build harness
cd mortgage_agents
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
$env:OPENROUTER_API_KEY="your-key"

# Run harness with naive agent
python harness.py --mode naive
# Run harness with smart agent
python harness.py --mode smart
```