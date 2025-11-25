import asyncio
import os
import sys
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from mcp_agent.app import MCPApp
from mcp_agent.agents.agent import Agent
from mcp_agent.workflows.llm.augmented_llm_anthropic import AnthropicAugmentedLLM

# Initialize MCP server
server = Server("mcp-basic-agent-server")

# Initialize the MCPApp
app = MCPApp(name="mcp_basic_agent")


def log(message: str):
    """Log to stderr to avoid interfering with MCP protocol on stdout."""
    print(message, file=sys.stderr)


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="read_file",
            description="Read the contents of a local file. Returns the file content as text.",
            inputSchema={
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "The path to the file to read (relative or absolute)"
                    }
                },
                "required": ["file_path"]
            }
        ),
        Tool(
            name="fetch_url",
            description="Fetch content from a URL and return it as text.",
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "The URL to fetch content from"
                    }
                },
                "required": ["url"]
            }
        ),
        Tool(
            name="summarize",
            description="Summarize the given content into a concise format.",
            inputSchema={
                "type": "object",
                "properties": {
                    "content": {
                        "type": "string",
                        "description": "The content to summarize"
                    },
                    "max_length": {
                        "type": "integer",
                        "description": "Maximum length of the summary in characters (default: 280)",
                        "default": 280
                    }
                },
                "required": ["content"]
            }
        ),
        Tool(
            name="ask_agent",
            description="Ask the AI agent a question or give it a task. The agent can read files and fetch URLs.",
            inputSchema={
                "type": "object",
                "properties": {
                    "prompt": {
                        "type": "string",
                        "description": "The question or task for the agent"
                    }
                },
                "required": ["prompt"]
            }
        )
    ]


async def run_fetch_task(prompt: str) -> str:
    """Run a fetch task using only the fetch server."""
    async with app.run() as session:
        agent = Agent(
            name="fetcher",
            instruction="""You can fetch URLs and return their content.
                Return the requested information when asked.""",
            server_names=["fetch"],
        )

        async with agent:
            llm = await agent.attach_llm(AnthropicAugmentedLLM)
            result = await llm.generate_str(prompt)
            return result


async def run_file_task(prompt: str, file_path: str) -> str:
    """Run a file task using the filesystem server."""
    async with app.run() as session:
        context = session.context

        # Get the directory of the file to allow access
        abs_path = os.path.abspath(file_path)
        directory = os.path.dirname(abs_path)
        
        # Set the allowed directory for the filesystem server
        context.config.mcp.servers["filesystem"].args = [
            "-y", "@modelcontextprotocol/server-filesystem", directory
        ]

        agent = Agent(
            name="reader",
            instruction="""You can read local files.
                Return the requested information when asked.""",
            server_names=["filesystem"],
        )

        async with agent:
            llm = await agent.attach_llm(AnthropicAugmentedLLM)
            result = await llm.generate_str(prompt)
            return result


async def run_agent_task(prompt: str) -> str:
    """Run a general task using only the fetch server."""
    async with app.run() as session:
        agent = Agent(
            name="finder",
            instruction="""You can fetch URLs and return content.
                Return the requested information when asked.""",
            server_names=["fetch"],
        )

        async with agent:
            llm = await agent.attach_llm(AnthropicAugmentedLLM)
            result = await llm.generate_str(prompt)
            return result


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls."""
    try:
        if name == "read_file":
            file_path = arguments.get("file_path", "")
            prompt = f"Read and return the contents of the file: {file_path}"
            result = await run_file_task(prompt, file_path)
            return [TextContent(type="text", text=result)]

        elif name == "fetch_url":
            url = arguments.get("url", "")
            prompt = f"Fetch the content from this URL and return it: {url}"
            result = await run_fetch_task(prompt)
            return [TextContent(type="text", text=result)]

        elif name == "summarize":
            content = arguments.get("content", "")
            max_length = arguments.get("max_length", 280)
            prompt = f"Summarize the following content in {max_length} characters or less:\n\n{content}"
            result = await run_fetch_task(prompt)
            return [TextContent(type="text", text=result)]

        elif name == "ask_agent":
            prompt = arguments.get("prompt", "")
            result = await run_agent_task(prompt)
            return [TextContent(type="text", text=result)]

        else:
            return [TextContent(type="text", text=f"Unknown tool: {name}")]

    except Exception as e:
        return [TextContent(type="text", text=f"Error: {str(e)}")]


async def main():
    """Run the MCP server."""
    log("Starting MCP Basic Agent Server...")
    log("Available tools: read_file, fetch_url, summarize, ask_agent")
    log("Waiting for MCP client connection...")
    async with stdio_server() as (read_stream, write_stream):
        log("MCP Server is running!")
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
