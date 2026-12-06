from unittest.mock import AsyncMock, MagicMock

import httpx
import pytest

from langchain_slfguardian import (
    SLFGuardianCodeAudit,
    SLFGuardianClient,
    SLFGuardianCommandCheck,
    SLFGuardianDomainCheck,
    SLFGuardianPackageCheck,
    SLFGuardianPromptInjectionCheck,
    SLFGuardianSiteScan,
    SLFGuardianToolkit,
)
from langchain_tests.unit_tests import ToolsUnitTests


class TestPackageCheck(ToolsUnitTests):
    @property
    def tool_constructor(self):
        return SLFGuardianPackageCheck

    @property
    def tool_constructor_params(self):
        return {"api_key": "test-key"}

    @property
    def tool_invoke_params_example(self):
        return {"ecosystem": "npm", "name": "zod", "version": "4.6.7"}


class TestDomainCheck(ToolsUnitTests):
    @property
    def tool_constructor(self):
        return SLFGuardianDomainCheck

    @property
    def tool_constructor_params(self):
        return {"api_key": "test-key"}

    @property
    def tool_invoke_params_example(self):
        return {"domain": "slfguardian.com"}


class TestCommandCheck(ToolsUnitTests):
    @property
    def tool_constructor(self):
        return SLFGuardianCommandCheck

    @property
    def tool_constructor_params(self):
        return {"api_key": "test-key"}

    @property
    def tool_invoke_params_example(self):
        return {"command": "printf hello", "kind": "shell"}


class TestPromptInjectionCheck(ToolsUnitTests):
    @property
    def tool_constructor(self):
        return SLFGuardianPromptInjectionCheck

    @property
    def tool_constructor_params(self):
        return {"api_key": "test-key"}

    @property
    def tool_invoke_params_example(self):
        return {"text": "A neutral note about a project meeting."}


class TestCodeAudit(ToolsUnitTests):
    @property
    def tool_constructor(self):
        return SLFGuardianCodeAudit

    @property
    def tool_constructor_params(self):
        return {"api_key": "test-key"}

    @property
    def tool_invoke_params_example(self):
        return {"code": "const value = 1;", "path": "example.js"}


class TestSiteScan(ToolsUnitTests):
    @property
    def tool_constructor(self):
        return SLFGuardianSiteScan

    @property
    def tool_constructor_params(self):
        return {"api_key": "test-key"}

    @property
    def tool_invoke_params_example(self):
        return {"domain": "slfguardian.com"}


def test_toolkit_returns_six_tools_with_shared_client():
    client = SLFGuardianClient(api_key="test-key")
    tools = SLFGuardianToolkit(client=client).get_tools()

    assert [tool.name for tool in tools] == [
        "slf_guardian_check_package",
        "slf_guardian_check_domain",
        "slf_guardian_check_command",
        "slf_guardian_check_prompt",
        "slf_guardian_audit_code",
        "slf_guardian_scan_site",
    ]
    assert all(tool.client is client for tool in tools)


def test_tool_invocations_forward_each_json_schema(monkeypatch):
    from langchain_slfguardian import client as client_module

    fake = MagicMock()
    fake.__enter__.return_value = fake
    fake.post.return_value = httpx.Response(
        200,
        json={"ok": True},
        request=httpx.Request("POST", "https://unit.test"),
    )
    monkeypatch.setattr(client_module.httpx, "Client", lambda **kwargs: fake)
    client = SLFGuardianClient(api_key="test-key", base_url="https://unit-tools.test")
    cases = [
        (SLFGuardianPackageCheck, {"ecosystem": "npm", "name": "zod", "version": "4.6.7"}, "/v1/package"),
        (SLFGuardianDomainCheck, {"domain": "slfguardian.com"}, "/v1/domain"),
        (SLFGuardianCommandCheck, {"command": "printf hello", "kind": "shell"}, "/v1/command"),
        (SLFGuardianPromptInjectionCheck, {"text": "A neutral note."}, "/v1/prompt"),
        (SLFGuardianCodeAudit, {"code": "const safe = true;", "path": "sample.js"}, "/v1/audit"),
        (SLFGuardianSiteScan, {"domain": "slfguardian.com"}, "/v1/scan"),
    ]

    for tool_type, arguments, path in cases:
        fake.post.reset_mock()
        tool_type(client=client).invoke(arguments)
        assert fake.post.call_args.args == ("https://unit-tools.test" + path,)
        assert fake.post.call_args.kwargs["json"] == arguments


@pytest.mark.asyncio
async def test_tool_http_error_is_not_returned_as_a_pass(monkeypatch):
    from langchain_slfguardian import client as client_module

    fake = AsyncMock()
    fake.__aenter__.return_value = fake
    fake.post = AsyncMock(
        return_value=httpx.Response(
            402,
            json={"error": "credits exhausted"},
            request=httpx.Request("POST", "https://unit.test"),
        )
    )
    monkeypatch.setattr(client_module.httpx, "AsyncClient", lambda **kwargs: fake)
    result = await SLFGuardianDomainCheck(
        client=SLFGuardianClient(api_key="test-key", base_url="https://unit-tools-error.test")
    ).ainvoke({"domain": "example.com"})

    assert result["ok"] is False
    assert result["status"] == 402
    assert result["error"] == "credits exhausted"
