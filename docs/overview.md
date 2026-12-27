# Twiggy Genie Architecture & Overview

## Directory Layout
- `app/`: Python backend (`server.py`, `core.py`, `db.py`, `agent.py`)
- `web/`: Frontend UI (`index.html`, `styles.css`, `app.js`, `dish-images.js`, `images/`)
- `data/`: Restaurant, dish, and evaluation intent datasets (`restaurants.json`, `dishes.json`, `intents.json`)
- `tests/`: Automated MCP and API tests (`test_mcp.py`)
- `docs/`: Documentation

## Guardrails (Enforced in Code)
- **Allergen & diet filtering**: Profile and chat-session dietary limits and allergens block matching dishes in `app/core.py` and `app/agent.py`.
- **Confirmation flow**: `place_order` is blocked from the LLM; the backend places orders only after `preview_order` and explicit user `"yes"`, with a second `"yes"` required above Rs 2000.
- **5-minute single-use confirmation ID**: Bound to the user and cart state in Postgres (`previews`), hidden from the web UI and LLM responses.
- **Cart price limit**: Chat price limits (e.g., `under 300`) are enforced against projected cart totals in code.
- **Prompt-injection isolation**: Restaurant descriptions are never returned; tool outputs are wrapped as untrusted data.

## Endpoints
- **Web App**: `GET /`, `GET /web/*`
- **MCP**: `POST /mcp` (Streamable HTTP with `Authorization: Bearer <token>`)
- **Auth & Eval**: `POST /api/signup`, `POST /api/login`, `POST /api/eval/token`
- **REST Commerce & Profile**: `GET /api/restaurants`, `GET /api/restaurants/{restaurant_id}/menu`, `GET/POST /api/cart`, `POST /api/orders/preview`, `POST /api/orders`, `GET /api/orders/{order_id}`, `POST /api/orders/{order_id}/cancel`, `GET/PATCH/PUT /api/profile`
- **Genie Streaming Chat**: `POST /api/chat` (SSE)
