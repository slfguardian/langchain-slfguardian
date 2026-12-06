from unittest.mock import AsyncMock, MagicMock

import httpx
import pytest

from langchain_slfguardian import SLFGuardianClient
from langchain_slfguardian import client as client_module


def response(status, body):
    return httpx.Response(
        status,
        json=body,
        request=httpx.Request("POST", "https://unit.test"),
    )


def patch_sync_client(monkeypatch, handler):
    fake = MagicMock()
    fake.__enter__.return_value = fake
    fake.post.side_effect = handler
    monkeypatch.setattr(client_module.httpx, "Client", lambda **kwargs: fake)
    return fake


def test_explicit_key_precedes_environment(monkeypatch):
    monkeypatch.setenv("SLF_GUARDIAN_API_KEY", "environment-key")
    fake = patch_sync_client(monkeypatch, lambda *args, **kwargs: response(200, {"ok": True}))
    client = SLFGuardianClient(api_key="explicit-key", base_url="https://unit-explicit.test")

    assert client.check_domain(domain="example.com") == {"ok": True}
    assert fake.post.call_args.kwargs["headers"]["authorization"] == "Bearer explicit-key"
    assert fake.post.call_count == 1


def test_environment_key_precedes_free_key(monkeypatch):
    monkeypatch.setenv("SLF_GUARDIAN_API_KEY", "environment-key")
    fake = patch_sync_client(monkeypatch, lambda *args, **kwargs: response(200, {"ok": True}))
    client = SLFGuardianClient(base_url="https://unit-environment.test")

    assert client.check_domain(domain="example.com") == {"ok": True}
    assert fake.post.call_args.kwargs["headers"]["authorization"] == "Bearer environment-key"
    assert fake.post.call_count == 1


def test_creates_and_caches_one_free_key_per_base_url(monkeypatch):
    monkeypatch.delenv("SLF_GUARDIAN_API_KEY", raising=False)
    calls = []

    def handler(url, **kwargs):
        calls.append((url, kwargs))
        if url.endswith("/v1/keys"):
            return response(200, {"api_key": "slf_live_mock"})
        return response(200, {"ok": True})

    patch_sync_client(monkeypatch, handler)
    client = SLFGuardianClient(base_url="https://unit-key-cache.test")

    assert client.check_domain(domain="example.com") == {"ok": True}
    assert client.check_package(ecosystem="npm", name="zod") == {"ok": True}

    key_calls = [item for item in calls if item[0].endswith("/v1/keys")]
    assert len(key_calls) == 1
    assert key_calls[0][1]["json"] == {}
    api_calls = [item for item in calls if not item[0].endswith("/v1/keys")]
    assert len(api_calls) == 2
    assert all(call[1]["headers"]["authorization"] == "Bearer slf_live_mock" for call in api_calls)


def test_http_errors_are_returned_as_non_pass_results(monkeypatch):
    patch_sync_client(monkeypatch, lambda *args, **kwargs: response(402, {"error": "credits exhausted"}))
    client = SLFGuardianClient(api_key="test-key", base_url="https://unit-error.test")

    result = client.check_domain(domain="example.com")

    assert result["ok"] is False
    assert result["error"] == "credits exhausted"
    assert result["status"] == 402
    assert "https://slfguardian.com/pricing" in result["help"]


@pytest.mark.asyncio
async def test_async_client_sends_bearer_key_and_json(monkeypatch):
    fake = AsyncMock()
    fake.__aenter__.return_value = fake
    fake.post = AsyncMock(return_value=response(200, {"ok": True}))
    monkeypatch.setattr(client_module.httpx, "AsyncClient", lambda **kwargs: fake)
    client = SLFGuardianClient(api_key="async-key", base_url="https://unit-async.test")

    result = await client.apost("/v1/domain", {"domain": "example.com"})

    assert result == {"ok": True}
    assert fake.post.call_args.args == ("https://unit-async.test/v1/domain",)
    assert fake.post.call_args.kwargs["json"] == {"domain": "example.com"}
    assert fake.post.call_args.kwargs["headers"]["authorization"] == "Bearer async-key"


def test_sync_and_async_endpoint_helpers(monkeypatch):
    fake = patch_sync_client(monkeypatch, lambda *args, **kwargs: response(200, {"ok": True}))
    client = SLFGuardianClient(api_key="test-key", base_url="https://unit-endpoints.test")
    calls = [
        ("/v1/package", lambda: client.check_package(ecosystem="npm", name="zod")),
        ("/v1/domain", lambda: client.check_domain(domain="slfguardian.com")),
        ("/v1/command", lambda: client.check_command(command="printf hello", kind="shell")),
        ("/v1/prompt", lambda: client.check_prompt(text="A neutral note.")),
        ("/v1/audit", lambda: client.audit_code(code="const safe = true;", path="sample.js")),
        ("/v1/scan", lambda: client.scan_site(domain="slfguardian.com")),
    ]

    for path, call in calls:
        call()
        assert fake.post.call_args.args == ("https://unit-endpoints.test" + path,)


@pytest.mark.asyncio
async def test_async_endpoint_helpers(monkeypatch):
    fake = AsyncMock()
    fake.__aenter__.return_value = fake
    fake.post = AsyncMock(return_value=response(200, {"ok": True}))
    monkeypatch.setattr(client_module.httpx, "AsyncClient", lambda **kwargs: fake)
    client = SLFGuardianClient(api_key="test-key", base_url="https://unit-async-endpoints.test")
    calls = [
        ("/v1/package", lambda: client.acheck_package(ecosystem="npm", name="zod")),
        ("/v1/domain", lambda: client.acheck_domain(domain="slfguardian.com")),
        ("/v1/command", lambda: client.acheck_command(command="printf hello")),
        ("/v1/prompt", lambda: client.acheck_prompt(text="A neutral note.")),
        ("/v1/audit", lambda: client.aaudit_code(code="const safe = true;")),
        ("/v1/scan", lambda: client.ascan_site(domain="slfguardian.com")),
    ]

    for path, call in calls:
        await call()
        assert fake.post.call_args.args == ("https://unit-async-endpoints.test" + path,)


def test_package_client_is_importable():
    assert SLFGuardianClient
