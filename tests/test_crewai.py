import importlib.util
from unittest.mock import AsyncMock, MagicMock

import httpx
import pytest

pytest.importorskip("crewai")

from crewai.tools import BaseTool

from langchain_slfguardian import SLFGuardianClient
from langchain_slfguardian.crewai import slf_guardian_crewai_tools
from langchain_slfguardian import client as client_module


def test_factory_returns_six_crewai_tools():
    tools = slf_guardian_crewai_tools(api_key="test-key")

    assert len(tools) == 6
    assert all(isinstance(tool, BaseTool) for tool in tools)
    assert tools[0].args_schema.model_validate({"ecosystem": "npm", "name": "zod"})


def test_crewai_tool_sync_run_uses_guardian_client(monkeypatch):
    fake_client = MagicMock()
    fake_client.__enter__.return_value = fake_client
    fake_client.post.return_value = httpx.Response(
        200,
        json={"ok": True},
        request=httpx.Request("POST", "https://unit.test"),
    )
    monkeypatch.setattr(client_module.httpx, "Client", lambda **kwargs: fake_client)
    client = SLFGuardianClient(api_key="test-key", base_url="https://unit-crewai.test")
    tool = slf_guardian_crewai_tools(client=client)[1]

    result = tool.run(domain="slfguardian.com")

    assert result == {"ok": True}
    assert fake_client.post.call_args.args == ("https://unit-crewai.test/v1/domain",)
    assert fake_client.post.call_args.kwargs["json"] == {"domain": "slfguardian.com"}


@pytest.mark.asyncio
async def test_crewai_tool_async_run_uses_guardian_client(monkeypatch):
    fake_client = AsyncMock()
    fake_client.__aenter__.return_value = fake_client
    fake_client.post = AsyncMock(
        return_value=httpx.Response(
            200,
            json={"ok": True},
            request=httpx.Request("POST", "https://unit.test"),
        )
    )
    monkeypatch.setattr(client_module.httpx, "AsyncClient", lambda **kwargs: fake_client)
    client = SLFGuardianClient(api_key="test-key", base_url="https://unit-crewai-async.test")
    tool = slf_guardian_crewai_tools(client=client)[1]

    result = await tool.arun(domain="slfguardian.com")

    assert result == {"ok": True}
    assert fake_client.post.call_args.args == ("https://unit-crewai-async.test/v1/domain",)


def test_optional_crewai_dependency_is_available():
    assert importlib.util.find_spec("crewai")
