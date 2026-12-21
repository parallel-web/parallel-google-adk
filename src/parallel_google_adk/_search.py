"""Parallel Search API as ADK FunctionTools.

Most agents should prefer the Search MCP (https://search.parallel.ai/mcp) over
these FunctionTools — it's the same surface with no SDK dependency. This module
exists for users who want everything Parallel-related to flow through the
parallel-web SDK with a single auth path.
"""

from __future__ import annotations

from typing import Annotated, Any, Literal

from google.adk.tools import FunctionTool

from ._client import get_client


@FunctionTool
def web_search(
    objective: Annotated[
        str,
        "Natural-language description of what you want to find.",
    ],
    queries: Annotated[
        list[str],
        "Use 1–3 distinct keyword queries of 3–6 words each.",
    ],
    max_results: Annotated[
        int,
        "Maximum number of search results to return.",
    ] = 5,
    max_chars_total: Annotated[
        int | None,
        "Optional ceiling on total characters across all excerpts.",
    ] = None,
    mode: Annotated[
        Literal["turbo", "fast", "basic", "advanced"],
        "Use fast for most searches or advanced for complex questions.",
    ] = "fast",
) -> dict[str, Any]:
    """Search the web for current, citation-aware information.

    Describe the goal in objective and supply 1–3 keyword queries of 3–6 words
    each. Use fast by default, turbo for low latency, basic for longer snippets,
    or advanced for complex questions. Returns excerpts with source URLs and a
    session_id for web_fetch.
    """
    client = get_client()
    kwargs: dict[str, Any] = {
        "objective": objective,
        "mode": mode,
        "search_queries": list(queries),
        "advanced_settings": {"max_results": max_results},
    }
    if max_chars_total is not None:
        kwargs["max_chars_total"] = max_chars_total
    response = client.search(**kwargs)
    return response.model_dump()


@FunctionTool
def web_fetch(
    url: Annotated[str, "The URL to fetch. Must be a fully-qualified http(s) URL."],
    objective: Annotated[
        str | None,
        "What to verify on this page.",
    ] = None,
    queries: Annotated[
        list[str] | None,
        "Reuse the keyword queries that found this page.",
    ] = None,
    session_id: Annotated[
        str | None,
        "Use the session_id returned by web_search for this task.",
    ] = None,
) -> dict[str, Any]:
    """Read a single URL, including JavaScript-rendered pages and PDFs.

    Provide an objective or queries to focus the excerpts. If web_search
    found the URL, reuse its queries and session_id for the same task.
    If the page is unavailable, check errors. Use extract for multiple URLs.
    """
    client = get_client()
    kwargs: dict[str, Any] = {"urls": [url]}
    if objective is not None:
        kwargs["objective"] = objective
    if queries:
        kwargs["search_queries"] = list(queries)
    if session_id:
        kwargs["session_id"] = session_id
    response = client.extract(**kwargs)
    envelope = response.model_dump()
    results = envelope.get("results")
    if results:
        return results[0]
    # Extract can return HTTP 200 with a per-URL failure in errors.
    return {
        "url": url,
        "results": [],
        "errors": envelope.get("errors", []),
        "warnings": envelope.get("warnings"),
    }
