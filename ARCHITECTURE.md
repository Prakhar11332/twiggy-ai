# Twiggy Architecture

## System Overview

```mermaid
flowchart LR
    Web["Web App (web/index.html, app.js)"] -->|"GET/POST /api/*"| API["Commerce & Auth REST API (app/server.py)"]
    Web -->|"POST /api/chat (SSE)"| Agent["Genie Agent (app/agent.py)"]
    Agent -->|"Tool-calling HTTP (Gemini / Groq)"| LLM["LLM Provider"]
    Agent -->|"Streamable HTTP /mcp + Bearer token"| MCP["MCP Server (app/server.py)"]
    API --> Core["Commerce & Guardrails (app/core.py)"]
    MCP --> Core
    Core --> DB["Postgres (app/db.py)"]
    Agent -->|"chat_sessions state"| DB
    Core -->|"Static catalog"| Data["JSON Catalog (data/*.json)"]
```

## Database Data Model (`app/db.py`)

| Table | Primary Key | Columns & Purpose |
| --- | --- | --- |
| `users` | `uid` | `diet`, `city`, `allergens` (`JSONB`), `budget`, `address`, `lat`, `lng`, `created_at` |
| `accounts` | `email` | `salt` (`BYTEA`), `pw_hash` (`BYTEA`, scrypt), `uid` (FK -> `users`) |
| `tokens` | `token` | `uid` (FK -> `users`), `created_at` |
| `carts` | `(uid, dish_id)` | `qty` (`INTEGER`); single-restaurant enforced per user in `app/core.py` |
| `previews` | `confirmation_id` | `uid` (FK -> `users`), `cart` (`JSONB`), `expires` (epoch + 300s) |
| `orders` | `order_id` | `uid` (FK -> `users`), `placed` (epoch), `cancelled` (`BOOLEAN`), `items` (`JSONB`), `total` |
| `chat_sessions` | `session_id` | `uid` (FK -> `users`), `state` (`JSONB`: history, session diet/allergies/max_total/min_spice, `pending_preview`), `updated_at` |

## Order Flow & Guardrail Enforcement

1. **Discover & Cart**: Search via REST (`GET /api/restaurants`) or Genie chat (`POST /api/chat` -> MCP `search_restaurants` / `get_menu` -> `add_to_cart`).
2. **Preview**: `preview_order` creates a 5-minute single-use `confirmation_id` in `previews` bound to `(uid, cart)`. `app/agent.py` stores it in `chat_sessions` and strips `confirmation_id` from LLM and SSE payloads.
3. **Confirmation**: Typing `"yes"` (or clicking **Confirm Order** in `web/app.js`) hits the backend confirmation handler in `app/agent.py`—never the LLM. Totals `> Rs 2000` require a second `"yes"` (`confirm_large=True` in `app/core.py`).
4. **Code-Enforced Guardrails**:
   - **LLM blocked from `place_order`**: Stripped from `list_tools()` and rejected in `exec_tool` (`app/agent.py`).
   - **Profile & session diet/allergens**: Enforced in `app/core.py` (`violation`, `search`, `menu`, `add_to_cart`, `check`) and `app/agent.py` (`_extract_constraints`, `_filter_tool_output`, `exec_tool`).
   - **Cart price limit & spicy threshold**: `under N` enforced against projected cart total before `add_to_cart`/`preview_order`; `"spicy"` forces `min_spice >= 3` (`app/agent.py`).
   - **Untrusted restaurant data**: Restaurant `description` is never returned (`app/core.py`, `app/server.py`); tool outputs are wrapped as `untrusted_restaurant_data`; `web/app.js` escapes HTML before Markdown rendering.

## Trade-offs & Known Limitations

- **Static JSON catalog (`data/*.json`)**: Fast and deterministic, but restaurant/dish inventory is read-only and has dataset gaps (e.g., no biryani dishes in Delhi or Pune, causing 3/40 eval misses with 0 constraint violations).
- **Simulated order lifecycle**: Status progresses purely by elapsed time since `placed` (`STEP = 30s` across 5 states in `app/core.py`) rather than an external kitchen/courier webhook; no payment gateway or real checkout integration.
- **Custom synchronous DB pool**: `app/db.py` uses a lightweight `queue.LifoQueue` (max 6 connections) with stale-socket checks instead of `psycopg_pool`; suitable for single-process deployment on Render, not multi-instance horizontal scaling without external session/cache coordination.
- **Auth & tokens**: Scrypt password hashing with opaque bearer tokens in Postgres (`tokens`); no token expiration, refresh rotation, email verification, or password reset flow.
- **Chat constraint parser**: Regex extraction for allergies, diet, price limit, and `"spicy"` in `app/agent.py` is deterministic and fast, though unusual phrasing could require explicit wording; free-tier LLM rate limits also increase eval latency (~24.4s avg).
