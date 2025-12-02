#!/usr/bin/env python3
"""Simple MCP Text Editor Server for testing."""

import asyncio
import json
import logging
import sys
from typing import Any, Dict, List

import mcp.types as types
from mcp.server import NotificationOptions, Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mcp-text-editor")

# Create server
server = Server("mcp-text-editor")


@server.list_tools()
async def handle_list_tools() -> List[types.Tool]:
    """List available tools."""
    return [
        types.Tool(
            name="get_text_file_contents",
            description="Get the contents of a text file",
            inputSchema={
                "type": "object",
                "properties": {
                    "file_path": {"type": "string", "description": "Path to the text file"}
                },
                "required": ["file_path"]
            }
        ),
        types.Tool(
            name="create_text_file",
            description="Create a new text file",
            inputSchema={
                "type": "object",
                "properties": {
                    "file_path": {"type": "string", "description": "Path to create the file"},
                    "contents": {"type": "string", "description": "Contents of the file"}
                },
                "required": ["file_path", "contents"]
            }
        )
    ]


@server.call_tool()
async def handle_call_tool(
    name: str, arguments: Dict[str, Any] | None
) -> List[types.TextContent]:
    """Handle tool calls."""
    if arguments is None:
        arguments = {}
    
    if name == "get_text_file_contents":
        file_path = arguments.get("file_path", "")
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                contents = f.read()
            return [types.TextContent(
                type="text",
                text=f"Contents of {file_path}:\n{contents}"
            )]
        except Exception as e:
            return [types.TextContent(
                type="text", 
                text=f"Error reading file {file_path}: {str(e)}"
            )]
    
    elif name == "create_text_file":
        file_path = arguments.get("file_path", "")
        contents = arguments.get("contents", "")
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(contents)
            return [types.TextContent(
                type="text",
                text=f"Successfully created file {file_path}"
            )]
        except Exception as e:
            return [types.TextContent(
                type="text",
                text=f"Error creating file {file_path}: {str(e)}"
            )]
    
    else:
        raise ValueError(f"Unknown tool: {name}")


async def main():
    """Main entry point."""
    logger.info("Starting MCP text editor server")
    
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="mcp-text-editor",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )


if __name__ == "__main__":
    asyncio.run(main())