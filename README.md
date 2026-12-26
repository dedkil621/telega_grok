# Telegram Personal MCP

A private Telegram MCP server for one account. It supports reading recent chats/messages and sending one message to one explicitly specified chat.

## Security
- Every MCP request requires `Authorization: Bearer <MCP_ACCESS_TOKEN>`.
- `/healthz` exposes only a basic health status.
- Telegram API credentials and the session string belong only in Render Environment variables. Never commit them to GitHub or paste them into chats.
- The send tool is for one approved recipient and one approved message, not bulk messaging.

## Render setup
Create a Python web service from this repository:
- Build command: `pip install -r requirements.txt`
- Start command: `python main.py`
- Health check: `/healthz`

Set these environment variables in Render:
- `MCP_ACCESS_TOKEN`: a long random secret (already generated for this deployment; keep it private).
- `TELEGRAM_API_ID`: API ID from your Telegram developer settings.
- `TELEGRAM_API_HASH`: API hash from your Telegram developer settings.
- `TELEGRAM_SESSION_STRING`: a Telethon StringSession generated locally on your own device.

Do not share the session string with anyone. Anyone who obtains it may access the Telegram account.

## MCP endpoint
The endpoint is `https://YOUR-RENDER-SERVICE.onrender.com/mcp`.
Configure the MCP client to send the HTTP header:
`Authorization: Bearer YOUR_MCP_ACCESS_TOKEN`.

Tools: `get_my_account`, `list_dialogs`, `get_messages`, `send_message`.
