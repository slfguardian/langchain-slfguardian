"""LangChain tools backed by the SLF Guardian API."""

from __future__ import annotations

from typing import Any, ClassVar, List, Literal, Optional, Type

from pydantic import BaseModel, ConfigDict, Field

from langchain_core.tools import BaseTool, BaseToolkit

from .client import DEFAULT_BASE_URL, SLFGuardianClient


class PackageCheckInput(BaseModel):
    ecosystem: Literal["npm", "pypi"]
    name: str
    version: Optional[str] = None


class DomainCheckInput(BaseModel):
    domain: str


class CommandCheckInput(BaseModel):
    command: str
    kind: Optional[Literal["shell", "sql", "auto"]] = None


class PromptCheckInput(BaseModel):
    text: Optional[str] = None
    html: Optional[str] = None
    url: Optional[str] = None


class CodeAuditFileInput(BaseModel):
    path: str
    content: str


class CodeAuditInput(BaseModel):
    code: Optional[str] = None
    path: Optional[str] = None
    files: Optional[List[CodeAuditFileInput]] = None


class SiteScanInput(BaseModel):
    domain: str


class SLFGuardianBaseTool(BaseTool):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    client: Optional[SLFGuardianClient] = Field(default=None, exclude=True, repr=False)
    api_key: Optional[str] = Field(default=None, exclude=True, repr=False)
    base_url: str = Field(default=DEFAULT_BASE_URL, exclude=True, repr=False)

    endpoint: ClassVar[str]

    def _get_client(self) -> SLFGuardianClient:
        if self.client is not None:
            return self.client
        return SLFGuardianClient(api_key=self.api_key, base_url=self.base_url)

    def _run(self, run_manager: Optional[Any] = None, **kwargs: Any) -> dict:
        return self._get_client().post(self.endpoint, kwargs)

    async def _arun(self, run_manager: Optional[Any] = None, **kwargs: Any) -> dict:
        return await self._get_client().apost(self.endpoint, kwargs)


class SLFGuardianPackageCheck(SLFGuardianBaseTool):
    name: str = "slf_guardian_check_package"
    description: str = (
        "Call before npm/pip install or when an agent names a dependency: verifies the package exists, is maintained, "
        "and is not a typosquat, returns safe_to_install."
    )
    args_schema: Type[BaseModel] = PackageCheckInput
    endpoint: ClassVar[str] = "/v1/package"


class SLFGuardianDomainCheck(SLFGuardianBaseTool):
    name: str = "slf_guardian_check_domain"
    description: str = (
        "Call before an agent opens a link, calls a webhook or trusts a login page: returns domain age, resolution "
        "and reputation with a safe_to_trust verdict."
    )
    args_schema: Type[BaseModel] = DomainCheckInput
    endpoint: ClassVar[str] = "/v1/domain"


class SLFGuardianCommandCheck(SLFGuardianBaseTool):
    name: str = "slf_guardian_check_command"
    description: str = (
        "Call before executing a shell or SQL command, especially destructive or irreversible ones: returns risk, "
        "reversibility and whether human approval is required."
    )
    args_schema: Type[BaseModel] = CommandCheckInput
    endpoint: ClassVar[str] = "/v1/command"


class SLFGuardianPromptInjectionCheck(SLFGuardianBaseTool):
    name: str = "slf_guardian_check_prompt"
    description: str = (
        "Call on any untrusted text, HTML or URL an agent is about to follow: returns a prompt-injection verdict "
        "and the exact matched span, so the agent can stop before acting."
    )
    args_schema: Type[BaseModel] = PromptCheckInput
    endpoint: ClassVar[str] = "/v1/prompt"


class SLFGuardianCodeAudit(SLFGuardianBaseTool):
    name: str = "slf_guardian_audit_code"
    description: str = (
        "Call before running code you or another agent generated, or before delivering a repo as done: static audit "
        "returns a verdict plus line-numbered findings."
    )
    args_schema: Type[BaseModel] = CodeAuditInput
    endpoint: ClassVar[str] = "/v1/audit"


class SLFGuardianSiteScan(SLFGuardianBaseTool):
    name: str = "slf_guardian_scan_site"
    description: str = (
        "Call when you need a quick outside-in check of a website an agent will interact with: passive TLS, header "
        "and exposure findings with a 0-100 score."
    )
    args_schema: Type[BaseModel] = SiteScanInput
    endpoint: ClassVar[str] = "/v1/scan"


class SLFGuardianToolkit(BaseToolkit):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    api_key: Optional[str] = Field(default=None, exclude=True, repr=False)
    base_url: str = Field(default=DEFAULT_BASE_URL, exclude=True, repr=False)
    client: Optional[SLFGuardianClient] = Field(default=None, exclude=True, repr=False)

    def get_tools(self) -> List[BaseTool]:
        common = {
            "api_key": self.api_key,
            "base_url": self.base_url,
            "client": self.client,
        }
        return [
            SLFGuardianPackageCheck(**common),
            SLFGuardianDomainCheck(**common),
            SLFGuardianCommandCheck(**common),
            SLFGuardianPromptInjectionCheck(**common),
            SLFGuardianCodeAudit(**common),
            SLFGuardianSiteScan(**common),
        ]
