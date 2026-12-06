import json
import os

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_groq import ChatGroq

from langchain_slfguardian import SLFGuardianPackageCheck


if not os.environ.get("SLF_GUARDIAN_API_KEY"):
    raise RuntimeError("SLF_GUARDIAN_API_KEY must be set for the API tool call.")
if not os.environ.get("GROQ_API_KEY"):
    raise RuntimeError("GROQ_API_KEY must be set for the model call.")

tool = SLFGuardianPackageCheck(api_key=os.environ["SLF_GUARDIAN_API_KEY"])
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You must call `slf_guardian_check_package` with the exact ecosystem and package the user names. "
            "Wait for the tool result, then summarize it.",
        ),
        ("human", "{input}"),
        MessagesPlaceholder("agent_scratchpad"),
    ]
)
model = ChatGroq(model="qwen/qwen3.8-27b", temperature=0)
agent = create_tool_calling_agent(model, [tool], prompt)
result = AgentExecutor(agent=agent, tools=[tool], max_iterations=3, verbose=False).invoke(
    {
        "input": "Call slf_guardian_check_package for npm package zod before I install it, then summarize the API result."
    }
)

steps = result.get("intermediate_steps", [])
if not steps:
    raise RuntimeError("The model did not call the package-check tool.")
tool_result = steps[0][1]
if isinstance(tool_result, dict) and tool_result.get("ok") is False:
    raise RuntimeError("The API tool call failed.")
print(
    json.dumps(
        {
            "tool_calls": len(steps),
            "tool_name": tool.name,
            "tool_result": tool_result,
            "output": result.get("output"),
        },
        indent=2,
    )
)
