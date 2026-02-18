from langchain.callbacks.base import AsyncCallbackHandler
from fastapi import WebSocket
from typing import Any, Dict
import json

class WebSocketCallbackHandler(AsyncCallbackHandler):
    def __init__(self, websocket: WebSocket):
        self.websocket = websocket

    async def on_agent_action(self, action: Any, **kwargs: Any) -> Any:
        message = {
            "type": "agent_action",
            "tool": action.tool,
            "tool_input": action.tool_input,
        }
        await self.websocket.send_text(json.dumps(message))

    async def on_tool_end(self, output: str, **kwargs: Any) -> Any:
        message = {
            "type": "tool_output",
            "output": output,
        }
        await self.websocket.send_text(json.dumps(message))
