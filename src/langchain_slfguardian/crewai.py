"""Optional CrewAI wrappers; install the ``crewai`` extra to use them."""

from __future__ import annotations

from typing import Any, List, Optional

from crewai.tools import BaseTool
from pydantic import ConfigDict, Field

from .client import DEFAULT_BASE_URL, SLFGuardianClient
from .tools import SLFGuardianToolkit


class _SLFGuardianCrewAITool(BaseTool):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    endpoint: str = Field(exclude=True, repr=False)
    client: Optional[SLFGuardianClient] = Field(default=None, exclude=True, repr=False)
    api_key: Optional[str] = Field(default=None, exclude=True, repr=False)
    base_url: str = Field(default=DEFAULT_BASE_URL, exclude=True, repr=False)

    def _get_client(self) -> SLFGuardianClient:
        if self.client is not None:
            return self.client
        return SLFGuardianClient(api_key=self.api_key, base_url=self.base_url)

    def _run(self, *args: Any, **kwargs: Any) -> dict:
        if args and isinstance(args[0], dict):
            kwargs = {**args[0], **kwargs}
        return self._get_client().post(self.endpoint, kwargs)

    async def _arun(self, *args: Any, **kwargs: Any) -> dict:
        if args and isinstance(args[0], dict):
            kwargs = {**args[0], **kwargs}
        return await self._get_client().apost(self.endpoint, kwargs)


def slf_guardian_crewai_tools(
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    client: Optional[SLFGuardianClient] = None,
) -> List[BaseTool]:
    """Return six CrewAI ``BaseTool`` wrappers for the SLF Guardian API."""
    guardian_client = client or SLFGuardianClient(api_key=api_key, base_url=base_url)
    langchain_tools = SLFGuardianToolkit(client=guardian_client).get_tools()
    return [
        _SLFGuardianCrewAITool(
            name=tool.name,
            description=tool.description,
            args_schema=tool.args_schema,
            endpoint=tool.endpoint,
            client=guardian_client,
        )
        for tool in langchain_tools
    ]
