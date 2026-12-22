"""Run the Task tools against a real ``Parallel`` client with a mocked transport.

The other unit tests stub the client, so they cannot notice when a tool calls an
SDK method that the installed parallel-web version no longer has. These tests
exercise the real SDK surface and only fake the HTTP layer.
"""

from __future__ import annotations

import json
from typing import Any

import httpx
import pytest
from parallel import Parallel

from parallel_google_adk import _task, enrich

RUN = {
    "run_id": "trun_123",
    "status": "completed",
    "is_active": False,
    "processor": "core",
    "created_at": "2026-12-01T00:00:00Z",
    "modified_at": "2026-12-01T00:00:05Z",
}


@pytest.fixture
def requests_seen(monkeypatch: pytest.MonkeyPatch) -> list[httpx.Request]:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        if request.method == "POST" and request.url.path == "/v1/tasks/runs":
            return httpx.Response(
                200, json={**RUN, "status": "queued", "is_active": True}
            )
        if (
            request.method == "GET"
            and request.url.path == "/v1/tasks/runs/trun_123/result"
        ):
            return httpx.Response(
                200,
                json={
                    "run": RUN,
                    "output": {
                        "type": "json",
                        "content": {"ceo": "Parag Agrawal"},
                        "basis": [],
                    },
                },
            )
        return httpx.Response(
            404, json={"error": f"unexpected {request.method} {request.url.path}"}
        )

    client = Parallel(
        api_key="test-key",
        base_url="https://api.parallel.test",
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
        max_retries=0,
    )
    monkeypatch.setattr(_task, "get_client", lambda: client)
    return seen


def test_enrich_works_with_the_installed_sdk(
    requests_seen: list[httpx.Request],
) -> None:
    schema = {"type": "object", "properties": {"ceo": {"type": "string"}}}
    out: dict[str, Any] = enrich.func(
        objective="Find the CEO",
        inputs_json='[{"name": "Parallel Web Systems"}]',
        output_schema_json=json.dumps(schema),
        processor="core",
        timeout_seconds=30,
    )

    create, result = requests_seen
    assert create.method == "POST" and create.url.path == "/v1/tasks/runs"
    body = json.loads(create.content)
    assert body["processor"] == "core"
    assert body["input"] == {
        "objective": "Find the CEO",
        "inputs": [{"name": "Parallel Web Systems"}],
    }
    assert body["task_spec"]["output_schema"] == {"type": "json", "json_schema": schema}

    assert result.url.path == "/v1/tasks/runs/trun_123/result"
    assert result.url.params["timeout"] == "30"
    assert out["output"]["content"] == {"ceo": "Parag Agrawal"}
    assert out["run"]["run_id"] == "trun_123"
