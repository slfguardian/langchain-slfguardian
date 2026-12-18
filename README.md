# langchain-slfguardian

Use SLF Guardian's six pre-action security checks as LangChain tools. The tools return the API JSON, including an explicit `{ "ok": false, ... }` object on HTTP errors; a failed check is never presented as a pass.

## Install

Install from PyPI:

```sh
pip install langchain-slfguardian
```

Or install from GitHub:

```sh
pip install git+https://github.com/slfguardian/langchain-slfguardian
```

Set `SLF_GUARDIAN_API_KEY` in the agent process, or pass `api_key` to the client, tool, or toolkit. A free key, created without signup, includes 500 checks per month:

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
| `SLFGuardianPackageCheck` | npm or PyPI package safety | $0.005 |
| `SLFGuardianDomainCheck` | domain trust and DNS | $0.01 |
| `SLFGuardianCommandCheck` | shell or SQL command risk | $0.01 |
| `SLFGuardianPromptInjectionCheck` | prompt-injection indicators | $0.01 |
| `SLFGuardianCodeAudit` | static source audit | $0.05 |
| `SLFGuardianSiteScan` | passive website scan | $0.02 |

Prices are x402 pay-per-call prices in USDC on Base for successful paid calls. Free API keys include 500 checks per month; monthly card plans via Polar are Starter ($9/month, 2,000 checks — [subscribe](https://buy.polar.sh/polar_cl_HrAM4nYxKI1GIO4cCxioS6yPQVaPfHAQ2UNGB4P5xaC)) and Team ($19/month, 10,000 checks — [subscribe](https://buy.polar.sh/polar_cl_nvGicOsZUjkHvuWJ5ZRe5IHUa8XXsosIMmpL713ZAEc)), or extra checks at 0.01 USD each prepaid. One key can be used with the Security API, MCP server and [Package Guard](https://slfguardian.com/package-guard). Each product has its own monthly quota of checks. See [API plans and limits](https://slfguardian.com/api).

`SLFGuardianClient` provides synchronous methods and `a`-prefixed async methods for all six endpoints.

## CrewAI

Install the optional integration and add its tools to a CrewAI agent:

```sh
pip install "langchain-slfguardian[crewai] @ git+https://github.com/slfguardian/langchain-slfguardian"
```

```python
from langchain_slfguardian.crewai import slf_guardian_crewai_tools

tools = slf_guardian_crewai_tools()
```
