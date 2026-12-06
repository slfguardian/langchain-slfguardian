import json
import os

from groq import BadRequestError
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

from langchain_slfguardian import SLFGuardianPackageCheck


if not os.environ.get("SLF_GUARDIAN_API_KEY"):
    raise RuntimeError("SLF_GUARDIAN_API_KEY must be set for the API tool call.")
if not os.environ.get("GROQ_API_KEY"):
    raise RuntimeError("GROQ_API_KEY must be set for the model call.")

tool = SLFGuardianPackageCheck(api_key=os.environ["SLF_GUARDIAN_API_KEY"])
model = ChatGroq(model="openai/gpt-oss-20b", temperature=0)
human_msg = HumanMessage(
    content="Check npm package zod before I install it, then summarize the API result."
)
tool_model = model.bind_tools([tool], tool_choice=tool.name)
try:
    ai_msg = tool_model.invoke([human_msg])
except BadRequestError as exc:
    if "tool" not in str(exc).lower():
        raise
    tool_model = model.bind_tools([tool], tool_choice="required")
    ai_msg = tool_model.invoke([human_msg])

if not ai_msg.tool_calls:
    raise RuntimeError("The model did not call the package-check tool.")
tool_call = ai_msg.tool_calls[0]
tool_msg = tool.invoke(tool_call)
content = tool_msg.content
if isinstance(content, dict):
    tool_result = content
elif isinstance(content, str):
    tool_result = json.loads(content)
elif isinstance(content, list):
    tool_result = json.loads(
        "".join(
            item.get("text", "") if isinstance(item, dict) else str(item)
            for item in content
        )
    )
else:
    raise RuntimeError("The package-check tool returned an unsupported content type.")
if not isinstance(tool_result, dict) or tool_result.get("ok") is not True:
    raise RuntimeError("The API tool call did not return an ok result.")

summary = model.invoke([human_msg, ai_msg, tool_msg])
print(
    json.dumps(
        {
            "tool_name": tool.name,
            "tool_call": tool_call,
            "tool_result": tool_result,
            "summary": summary.content,
        },
        indent=2,
    )
)
