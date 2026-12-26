import asyncio
import hmac
import os
from typing import Any

import uvicorn
from starlette.responses import JSONResponse
from telethon import TelegramClient
from telethon.sessions import StringSession
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Telegram Personal")
_client = None
_client_lock = asyncio.Lock()


async def telegram_client() -> TelegramClient:
    global _client
    api_id = os.getenv("TELEGRAM_API_ID", "").strip()
    api_hash = os.getenv("TELEGRAM_API_HASH", "").strip()
    session = os.getenv("TELEGRAM_SESSION_STRING", "").strip()
    if not (api_id and api_hash and session):
        raise RuntimeError(
            "Telegram is not configured yet. Add TELEGRAM_API_ID, "
            "TELEGRAM_API_HASH and TELEGRAM_SESSION_STRING in Render Environment."
        )
    async with _client_lock:
        if _client is None:
            _client = TelegramClient(StringSession(session), int(api_id), api_hash)
        if not _client.is_connected():
            await _client.connect()
        if not await _client.is_user_authorized():
            raise RuntimeError("The configured Telegram session is not authorized.")
        return _client


@mcp.tool()
async def get_my_account() -> dict[str, Any]:
    """Show the Telegram account currently connected to this private MCP server."""
    client = await telegram_client()
    me = await client.get_me()
    return {
        "id": me.id,
        "username": me.username,
        "first_name": me.first_name,
        "last_name": me.last_name,
        "phone": me.phone,
    }


@mcp.tool()
async def list_dialogs(limit: int = 25) -> list[dict[str, Any]]:
    """List recent Telegram chats. Maximum 50 chats per request."""
    client = await telegram_client()
    limit = max(1, min(int(limit), 50))
    result = []
    async for dialog in client.iter_dialogs(limit=limit):
        entity = dialog.entity
        result.append({
            "id": dialog.id,
            "name": dialog.name,
            "username": getattr(entity, "username", None),
            "unread_count": dialog.unread_count,
            "is_group": bool(dialog.is_group),
            "is_channel": bool(dialog.is_channel),
        })
    return result


@mcp.tool()
async def get_messages(chat: str, limit: int = 20) -> list[dict[str, Any]]:
    """Read recent messages from one explicitly named chat (@username or numeric chat ID). Maximum 30 messages."""
    client = await telegram_client()
    limit = max(1, min(int(limit), 30))
    entity = await client.get_entity(int(chat) if chat.lstrip("-").isdigit() else chat)
    result = []
    async for message in client.iter_messages(entity, limit=limit):
        result.append({
            "id": message.id,
            "date": message.date.isoformat() if message.date else None,
            "sender_id": message.sender_id,
            "text": message.message or "",
            "outgoing": bool(message.out),
        })
    return result


@mcp.tool()
async def send_message(chat: str, text: str) -> dict[str, Any]:
    """Send exactly one message to exactly one specified Telegram chat. Use only after the user has approved both the recipient and the exact message text. Never use for bulk or unsolicited messaging."""
    if not chat.strip() or not text.strip():
        raise ValueError("Both chat and message text are required.")
    if len(text) > 4000:
        raise ValueError("Message is too long (maximum 4000 characters).")
    client = await telegram_client()
    entity = await client.get_entity(int(chat) if chat.lstrip("-").isdigit() else chat)
    sent = await client.send_message(entity, text)
    return {"sent": True, "chat_id": sent.chat_id, "message_id": sent.id}


mcp_app = mcp.streamable_http_app(stateless_http=True)


async def app(scope, receive, send):
    if scope["type"] == "http" and scope.get("path") == "/healthz":
        response = JSONResponse({"ok": True, "service": "telegram-personal-mcp"})
        await response(scope, receive, send)
        return

    if scope["type"] == "http":
        expected = os.getenv("MCP_ACCESS_TOKEN", "")
        headers = dict(scope.get("headers", []))
        supplied = headers.get(b"authorization", b"").decode("latin-1")
        valid = bool(expected) and hmac.compare_digest(supplied, "Bearer " + expected)
        if not valid:
            response = JSONResponse(
                {"error": "unauthorized"},
                status_code=401,
                headers={"WWW-Authenticate": "Bearer"},
            )
            await response(scope, receive, send)
            return

    await mcp_app(scope, receive, send)


if __name__ == "__main__":
    if not os.getenv("MCP_ACCESS_TOKEN"):
        raise RuntimeError("MCP_ACCESS_TOKEN must be configured.")
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run(app, host="0.0.0.0", port=port)
