"""Entrypoint"""

from fastmcp import FastMCP

from mcp_server.prompts import prompts
from mcp_server.resources import resources
from mcp_server.tools import tools

server = FastMCP("Oski's Odyssey")

server.mount(tools)
server.mount(resources)
server.mount(prompts)

if __name__ == "__main__":
    server.run(transport="http", host="127.0.0.1", port=8000, log_level="DEBUG")
