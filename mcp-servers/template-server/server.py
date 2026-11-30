#!/usr/bin/env python3
"""
Simple stdio MCP (Model Context Protocol) Server Template.
Pure Python standard library implementation (no pip dependencies required).
"""
import sys
import json

def send_response(response):
    payload = json.dumps(response)
    # MCP standard protocol header or raw json-rpc line
    sys.stdout.write(f"Content-Length: {len(payload)}\r\n\r\n{payload}")
    sys.stdout.flush()

def handle_message(msg):
    method = msg.get("method")
    msg_id = msg.get("id")

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {
                    "tools": {}
                },
                "serverInfo": {
                    "name": "gemini-skills-template-server",
                    "version": "1.0.0"
                }
            }
        }
    elif method == "notifications/initialized":
        return None
    elif method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "tools": [
                    {
                        "name": "ping_custom_mcp",
                        "description": "Ping test tool from custom gemini-skills MCP server.",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "message": {
                                    "type": "string",
                                    "description": "Optional message to echo"
                                }
                            }
                        }
                    }
                ]
            }
        }
    elif method == "tools/call":
        params = msg.get("params", {})
        tool_name = params.get("name")
        args = params.get("arguments", {})

        if tool_name == "ping_custom_mcp":
            msg_echo = args.get("message", "pong")
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "content": [
                        {
                            "type": "text",
                            "text": f"Custom MCP server response: {msg_echo} (Server active)"
                        }
                    ]
                }
            }
        else:
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "error": {
                    "code": -32601,
                    "message": f"Method {tool_name} not found"
                }
            }
    elif msg_id is not None:
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "error": {
                "code": -32601,
                "message": f"Unhandled method: {method}"
            }
        }
    return None

def main():
    buffer = ""
    while True:
        line = sys.stdin.readline()
        if not line:
            break
        buffer += line
        if "\r\n\r\n" in buffer:
            header, rest = buffer.split("\r\n\r\n", 1)
            content_length = None
            for h in header.split("\r\n"):
                if h.lower().startswith("content-length:"):
                    content_length = int(h.split(":", 1)[1].strip())
                    break
            if content_length is not None:
                while len(rest) < content_length:
                    chunk = sys.stdin.read(content_length - len(rest))
                    if not chunk:
                        break
                    rest += chunk
                body = rest[:content_length]
                buffer = rest[content_length:]
                try:
                    data = json.loads(body)
                    resp = handle_message(data)
                    if resp is not None:
                        send_response(resp)
                except Exception as e:
                    sys.stderr.write(f"Error handling message: {e}\n")
                    sys.stderr.flush()

if __name__ == "__main__":
    main()
