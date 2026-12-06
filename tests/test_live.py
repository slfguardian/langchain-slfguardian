import os

import pytest

from langchain_slfguardian import SLFGuardianClient


@pytest.mark.live
def test_all_six_api_tools_live():
    api_key = os.environ.get("SLF_GUARDIAN_API_KEY")
    if not api_key:
        pytest.skip("Set SLF_GUARDIAN_API_KEY to run live API checks.")
    client = SLFGuardianClient(api_key=api_key)
    results = [
        ("check_package", client.check_package(ecosystem="npm", name="zod")),
        ("check_domain", client.check_domain(domain="slfguardian.com")),
        ("check_command", client.check_command(command="printf hello", kind="shell")),
        ("check_prompt", client.check_prompt(text="A neutral note about a project meeting.")),
        ("audit_code", client.audit_code(code="const value = 1;", path="example.js")),
        ("scan_site", client.scan_site(domain="slfguardian.com")),
    ]
    for name, result in results:
        assert result.get("ok") is True, "{} returned {!r}".format(name, result)
