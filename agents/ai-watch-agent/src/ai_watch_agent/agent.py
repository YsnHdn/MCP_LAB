import asyncio
import json
from pathlib import Path

from mcp import Client, StdioServerParameters
from ollama import AsyncClient

SERVER_DIR = Path(__file__).resolve().parents[4] / "servers" / "ai-watch"

SERVER_PARAMS = StdioServerParameters(
    command="uv",
    args=["--directory", str(SERVER_DIR), "run", "ai-watch"],
)

MODEL_NAME = "carstenuhlig/omnicoder-9b"
MAX_TURNS = 5


def to_ollama_tools(mcp_tools) -> list[dict]:
    """Convert a list of MCP tools to Ollama tool definitions."""
    return [
        {
            "type" : "function",
            "function" : {
                "name" : tool.name,
                "description" : tool.description or "",
                "parameters" : tool.input_schema
            }
        }
        for tool in mcp_tools
    ]

async def run_tool(client: Client, tool_name: str, arguments: dict) -> dict:
    """Call a tool on the MCP server and return its result for the model."""
    result = await client.call_tool(tool_name, arguments)
    if result.is_error:
        raise RuntimeError(f"Tool call failed: {result.error}")

    return json.dumps(result.structured_content, indent=2, ensure_ascii=False
    )

def print_history(messages: list) -> None:
    """Print the role of each message in the conversation."""
    for index, message in enumerate(messages, start=1):
        print(index, message["role"])

async def main() -> None:
    """Answer a question with the model , using the MCP tools when needed."""
    question = "Trouve 3 articles récents en vision par ordinateur sur la segmentation."
    messages =[{"role": "user", "content": question}]

    async with Client(SERVER_PARAMS) as client:
        mcp_tools = (await client.list_tools()).tools
        ollama_tools = to_ollama_tools(mcp_tools)
        llm = AsyncClient()

        for turn in range(MAX_TURNS):
            response = await llm.chat(
                model = MODEL_NAME,
                messages = messages,
                tools = ollama_tools,
                think = True,
                options = {
                    "temperature" : 0.3,
                }
            )
            messages.append(response.message)

            if not response.message.tool_calls:
                print("\n--- Final answer ---\n", response.message.content)
                print("\n--- Conversation history ---")
                print_history(messages)
                return
            
            for call in response.message.tool_calls:
                tool_name = call.function.name
                arguments = call.function.arguments
                print(f"\n--- Calling tool '{tool_name}' with arguments ---\n", arguments)
                output = await run_tool(client, tool_name, arguments)
                print(f"\n--- Tool '{tool_name}' returned ---\n", output)
                messages.append({"role": "tool", "tool_name": call.function.name, "content": output})
        
        print(f"Stopped after {MAX_TURNS} turns without a final answer.")
if __name__ == "__main__":
    asyncio.run(main())