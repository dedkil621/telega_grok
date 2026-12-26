# Telegram Personal MCP

A Telegram MCP server for one account. It can list chats, read recent messages, and send a single message to one specified chat.

## Security
- Every MCP request requires `Authorization: Bearer <MCP_ACCESS_TOKEN>`.
- `/healthz` exposes only a basic health status.
- Store Telegram credentials and the session string only in Render Environment variables. Never commit them to GitHub or paste them into chats.
- The send tool is intended for one user-approved recipient and exact message, not bulk messaging.

## Render
- Runtime: Python
- Build: `pip install -r requirements.txt`
- Start: `python main.py`
- Health check: `/healthz`

In the Render Dashboard, open the service's **Environment** page and add:
- `MCP_ACCESS_TOKEN`: create a long random secret; do not reuse any token that may have appeared in chat or logs.
- `TELEGRAM_API_ID`
- `TELEGRAM_API_HASH`
- `TELEGRAM_SESSION_STRING`: a Telethon StringSession generated locally on your own device. Do not share it.

The MCP endpoint is `https://YOUR-RENDER-SERVICE.onrender.com/mcp`. Configure your MCP client to send the HTTP header `Authorization: Bearer YOUR_MCP_ACCESS_TOKEN`.

Tools: `get_my_account`, `list_dialogs`, `get_messages`, `send_message`.
