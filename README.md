# MCP Agent Basic

An AI agent exposed as an MCP (Model Context Protocol) server.

## Overview

This project provides an AI-powered agent that can:
- Read local files
- Fetch content from URLs
- Summarize content
- Answer questions and perform tasks

The agent is exposed as an MCP server, making it accessible to any MCP-compatible client (VS Code, Claude Desktop, etc.).

## Prerequisites

- **Python 3.13+**
- **uv** - Python package manager
- **Anthropic API key** - Required for the AI agent
- **Node.js** (optional) - For better URL content extraction with Readability.js

## Installation

```bash
uv sync
```

## Usage

### Running the Agent (Standalone)

```bash
uv run main.py
```

### Running as MCP Server

```bash
uv run python mcp_server.py
```

## Available Tools

The MCP server exposes the following tools:

| Tool | Description | Parameters |
|------|-------------|------------|
| `read_file` | Read the contents of a local file | `file_path` (required) |
| `fetch_url` | Fetch content from a URL | `url` (required) |
| `summarize` | Summarize content into a concise format | `content` (required), `max_length` (optional, default: 280) |
| `ask_agent` | Ask the AI agent any question or task | `prompt` (required) |

## Configuration

### VS Code

Add to `.vscode/mcp.json` in your workspace:

```json
{
  "servers": {
    "mcp-basic-agent": {
      "type": "stdio",
      "command": "uv",
      "args": ["run", "python", "mcp_server.py"],
      "cwd": "E:\\Programming\\MCP-Agent-Basic"
    }
  }
}
```

### Claude Desktop

Add to your Claude Desktop config:

```json
{
  "mcpServers": {
    "mcp-basic-agent": {
      "command": "uv",
      "args": ["run", "python", "mcp_server.py"],
      "cwd": "/path/to/MCP-Agent-Basic"
    }
  }
}
```

## Environment Variables

Set your API keys in `mcp_agent.secrets.yaml`:

```yaml
anthropic:
  api_key: "your-api-key-here"
```

Or as environment variables:
- `ANTHROPIC_API_KEY` - For Claude models

## Troubleshooting

### Node.js Warning
If you see warnings about Node.js not being found, the fetch server will use Python-based article extraction instead of Readability.js. This still works but may produce slightly different results. Install Node.js v10+ for optimal URL fetching.

### MCP Protocol Issues
The server logs to stderr to avoid interfering with the MCP JSON-RPC protocol on stdout. Check the Output panel in VS Code (select "MCP" from the dropdown) for debug information.

## Reference

- [MCP Agent Documentation](https://docs.mcp-agent.com/get-started/quickstart)
- [Model Context Protocol](https://modelcontextprotocol.io)