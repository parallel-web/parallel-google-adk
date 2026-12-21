<p align="center">
  <img src="docs/assets/parallel.png" alt="Parallel" width="120" height="120" />
</p>

# parallel-google-adk

[![PyPI](https://img.shields.io/pypi/v/parallel-google-adk.svg)](https://pypi.org/project/parallel-google-adk/)
[![Python](https://img.shields.io/pypi/pyversions/parallel-google-adk.svg)](https://pypi.org/project/parallel-google-adk/)
[![License](https://img.shields.io/pypi/l/parallel-google-adk.svg)](LICENSE)

Google [Agent Development Kit](https://adk.dev) (ADK) tools and plugin for [Parallel](https://parallel.ai) — grounded web search, clean extraction, and cited deep research with structured output.

## Install

```bash
uv add parallel-google-adk           # or: pip install parallel-google-adk
export PARALLEL_API_KEY=your-key-here # get one at https://platform.parallel.ai
```

## Quickstart

```python
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

from parallel_google_adk import (
    web_search, web_fetch, extract,
    deep_research, enrich,
    ParallelTracingPlugin,
)

agent = LlmAgent(
    model="gemini-flash-latest",
    name="research_agent",
    instruction=(
        "You are a research assistant. Use web_search to find sources, "
        "web_fetch or extract for specific URLs, and deep_research for "
        "comprehensive cited reports."
    ),
    tools=[web_search, web_fetch, extract, deep_research, enrich],
)

# Plugins attach to the Runner, not the agent.
runner = Runner(
    agent=agent,
    app_name="my-app",
    session_service=InMemorySessionService(),
    plugins=[ParallelTracingPlugin()],
)
```

## Tools

| Tool | What it does |
|---|---|
| `web_search` | Search with a goal and short keyword queries. The tool now defaults to `fast`. Set `mode="advanced"` to keep the previous behavior. [Compare search modes](https://docs.parallel.ai/search/modes). |
| `web_fetch` | Read one URL. An optional `objective` or `queries` focuses the excerpts. For a search result, reuse the original `queries` and the returned `session_id` within the same task. |
| `extract` | Batch extraction across 1–20 URLs with optional objective. |
| `deep_research` | Multi-hop investigation with per-claim citations. Returns a markdown report. |
| `enrich` | Structured (JSON-Schema-conforming) enrichment of a list of entities. |

## Plugin

`ParallelTracingPlugin` records latency, citation count, and (when reported) cost for every Parallel tool call. Read the trace from `tool_context.state["_parallel_calls"]`.

## MCP alternative

If you only need Search and Fetch, you can connect ADK directly to [Parallel MCP](https://docs.parallel.ai/integrations/mcp/quickstart) without installing this package. Install MCP support with `pip install 'google-adk[mcp]'`.

```python
import os
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset

McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url="https://mcp.parallel.ai/mcp",
        headers={"Authorization": f"Bearer {os.environ['PARALLEL_API_KEY']}"},
    ),
    tool_filter=["web_search", "web_fetch"],
)
```

This package is the typed-FunctionTool path for users who want fine-grained schemas, hidden polling, structured enrichment, and tracing.

## Examples

See [`examples/research_agent.py`](examples/research_agent.py) for a runnable demo. A run looks like this:

![Research agent run](docs/assets/research_agent.png)

## Development

```bash
pip install -e ".[dev]"
pytest                              # unit tests (no network)
pytest tests/integration/           # live API smoke (needs PARALLEL_API_KEY + GOOGLE_API_KEY)
```

## License

MIT
