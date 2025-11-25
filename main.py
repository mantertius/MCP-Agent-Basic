import asyncio
import os
import time

from mcp_agent.app import MCPApp
from mcp_agent.agents.agent import Agent
from mcp_agent.workflows.llm.augmented_llm_anthropic import AnthropicAugmentedLLM

app = MCPApp(name="mcp_basic_agent")

@app.tool()
async def example_usage() -> str:
    async with app.run() as session:
        logger = session.logger
        context = session.context

        # Let the filesystem server access the current directory
        context.config.mcp.servers["filesystem"].args.extend([os.getcwd()])

        agent = Agent(
            name="finder",
            instruction="""You can read local files or fetch URLs.
                Return the requested information when asked.""",
            server_names=["fetch", "filesystem"],
        )

        async with agent:
            logger.info("Connected MCP servers", data=list(context.server_registry.registry.keys()))

            llm = await agent.attach_llm(AnthropicAugmentedLLM)
            result = await llm.generate_str(
                "Print the contents of README.md verbatim; create it first if missing"
            )
            logger.info("README contents", data=result)

            result = await llm.generate_str(
                "Fetch the first two paragraphs from https://modelcontextprotocol.io/introduction"
            )
            logger.info("Fetched content", data=result)

            tweet = await llm.generate_str(
                "Summarize that content in a 140-character tweet"
            )
            logger.info("Tweet", data=tweet)
            return tweet

if __name__ == "__main__":
    start = time.time()
    asyncio.run(example_usage())
    end = time.time()
    print(f"Finished in {end - start:.2f}s")