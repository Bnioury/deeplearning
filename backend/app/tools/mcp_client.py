import asyncio
from contextlib import AsyncExitStack
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_core.tools import tool
import sys

# We'll use a global variable to hold the MCP session
# In a real app, this should be managed more carefully
_mcp_session = None
_exit_stack = AsyncExitStack()

async def init_mcp_client(server_script_path: str):
    """Initialize the MCP client connecting to the given server script."""
    global _mcp_session
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[server_script_path]
    )
    stdio_transport = await _exit_stack.enter_async_context(stdio_client(server_params))
    stdio, write = stdio_transport
    _mcp_session = await _exit_stack.enter_async_context(ClientSession(stdio, write))
    await _mcp_session.initialize()
    print("MCP Client initialized.")

async def cleanup_mcp_client():
    await _exit_stack.aclose()

@tool
def get_medical_guidelines_tool(symptom: str) -> str:
    """Get general medical guidelines and red flags for a specific symptom via MCP.
    
    Args:
        symptom: The main symptom to look up.
    """
    if not _mcp_session:
        return "Error: MCP Client not initialized."
    
    # Run the async call synchronously since LangChain tools are often called synchronously
    # Alternatively, this can be an async tool, but keeping it sync is easier for some agents
    try:
        # Since we are likely in an event loop, we should use the existing loop
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # If we are already in an async context, this might fail unless we use nest_asyncio or make the tool async
            # Let's make it an async tool instead to be safe!
            pass
    except RuntimeError:
        pass
        
    raise NotImplementedError("Use async_get_medical_guidelines_tool instead")

from langchain_core.tools import StructuredTool

async def async_mcp_call(symptom: str) -> str:
    if not _mcp_session:
        return "Error: MCP Client not initialized."
    result = await _mcp_session.call_tool("get_medical_guidelines", {"symptom": symptom})
    return result.content[0].text

mcp_medical_guidelines = StructuredTool.from_function(
    coroutine=async_mcp_call,
    name="get_medical_guidelines",
    description="Get general medical guidelines and red flags for a specific symptom."
)
