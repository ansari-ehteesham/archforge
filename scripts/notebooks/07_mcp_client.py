from dotenv import load_dotenv
load_dotenv()

import asyncio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters

from langchain_core.tools import StructuredTool
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.messages import HumanMessage, SystemMessage

ROOT_DIR = Path(__file__).resolve().parents[2]
SERVER_PATH = ROOT_DIR / "scripts" / "notebooks" / "07_mcp_server.py"

server_params = StdioServerParameters(
    command=sys.executable,
    args=[str(SERVER_PATH)],
    cwd=str(ROOT_DIR),
)

# Initialise the Chat Model
model = init_chat_model(
    model="gemini-3.5-flash-lite",
    model_provider="google_genai",
    temperature=1.0,
    max_tokens=1000,
    timeout=20,
    max_retries=3
)

def mcp_tool_to_langchain(session: Client, mcp_tool) -> StructuredTool:
    async def _call_tool(**kwargs):
        result = await session.call_tool(name=mcp_tool.name, arguments=kwargs)
        
        parts = [block.text for block in result.content if hasattr(block, "text")]
        
        return "\n".join(parts) if parts else str(result.content)
    
    return StructuredTool.from_function(
        func=None,
        coroutine=_call_tool,
        name=mcp_tool.name,
        description=mcp_tool.description or "",
        args_schema=mcp_tool.input_schema
    )


async def main(user_query: str):
    async with Client(server=server_params) as client:
        tool_list = await client.list_tools()
        print("\nSystem Executable Line - ", sys.executable)
        
        # Get the Prompt Template from the MCP Server
        prompt_template = await client.get_prompt(name="AboutPeople", arguments={})
        mcp_prompt_text = "\n".join(
            msg.content.text
            for msg in prompt_template.messages
            if hasattr(msg.content, "text")
        )
        
        print(f"Prompt Template from the MCP Server - \n{mcp_prompt_text}\n")
        
        # Get the Resource from the MCP Server
        resource_res = await client.read_resource(
            "https://en.wikipedia.org/wiki/Adolf_Hitler"
        )
        resource_text = "\n".join(
            item.text
            for item in resource_res.contents
            if hasattr(item, "text")
        )[:2000]
        
        print(f"Resource text from the MCP Server -\n{resource_text}\n")
        
        # Get the Tool list and convert it into the langchain structure
        tool_list = await client.list_tools()
        lc_tools = [mcp_tool_to_langchain(session=client, mcp_tool=tool) for tool in tool_list.tools]
        
        print(f"MCP Server to Langchain Tools - \n{lc_tools}\n")
        
        
        # Prepare the System Message
        sys_prompt = SystemMessage(
            content=(
                f"{mcp_prompt_text}\n\n"
                f"Reference Content: \n{resource_text}"
            )
        )
        
        agent = create_agent(
            model=model,
            system_prompt=sys_prompt,
            tools=lc_tools,
        )
        
        # Invoke the Agent Async
        
        response = await agent.ainvoke(
            input={
                "messages": [
                    HumanMessage(content=user_query)
                ]
            }
        )
        
        return response["messages"][-1].content
        
        
        


if __name__ == "__main__":
    result = asyncio.run(main("Give me a brief historical overview based on the resource."))
    print(result)