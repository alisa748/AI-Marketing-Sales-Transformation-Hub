from server import mcp

mcp.settings.host = "127.0.0.1"
mcp.settings.port = 8765
mcp.settings.streamable_http_path = "/mcp"

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
