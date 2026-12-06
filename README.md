# langchain-slfguardian

Use SLF Guardian's six pre-action security checks as LangChain tools. The tools return the API JSON, including an explicit `{ "ok": false, ... }` object on HTTP errors; a failed check is never presented as a pass.

## Install

```sh
pip install langchain-slfguardian
```

Set `SLF_GUARDIAN_API_KEY` in the agent process, or pass `api_key` to the client, tool, or toolkit. A no-signup key provides 50 calls:

```sh
curl -X POST https://slfguardian.com/v1/keys \
  -H 'Content-Type: application/json' \
  -d '{}'
```

If no key is supplied, the package lazily creates one and caches it for the process.

## Use the toolkit

```python
from langchain_slfguardian import SLFGuardianToolkit

tools = SLFGuardianToolkit().get_tools()
agent = create_agent(model, tools)
```

Or select a tool directly:

```python
from langchain_slfguardian import SLFGuardianPackageCheck

tool = SLFGuardianPackageCheck()
result = tool.invoke({"ecosystem": "npm", "name": "zod"})
```

## Tools and prices

| Tool | API check | Price per call |
| --- | --- | ---: |
| `SLFGuardianPackageCheck` | npm or PyPI package safety | $0.02 |
| `SLFGuardianDomainCheck` | domain trust and DNS | $0.01 |
| `SLFGuardianCommandCheck` | shell or SQL command risk | $0.01 |
| `SLFGuardianPromptInjectionCheck` | prompt-injection indicators | $0.01 |
| `SLFGuardianCodeAudit` | static source audit | $0.05 |
| `SLFGuardianSiteScan` | passive website scan | $0.10 |

Prices are in USDC on Base for successful paid calls. New API keys include 50 free calls; see [pricing](https://slfguardian.com/pricing) for top-up options.

`SLFGuardianClient` provides synchronous methods and `a`-prefixed async methods for all six endpoints.

## CrewAI

Install the optional integration and add its tools to a CrewAI agent:

```sh
pip install "langchain-slfguardian[crewai]"
```

```python
from langchain_slfguardian.crewai import slf_guardian_crewai_tools

tools = slf_guardian_crewai_tools()
```
