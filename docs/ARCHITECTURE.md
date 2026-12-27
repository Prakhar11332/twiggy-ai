# Twiggy Architecture

## System Overview

```mermaid
flowchart LR
    Web["Web App (web/index.html, app.js)"] -->|"GET /api/restaurants, /api/cart, /api/orders, /api/profile"| API["Commerce & Auth REST API (app/server.py)"]
    Web -->|"POST /api/chat (SSE)"| Agent["Genie Agent (app/agent.py)"]
    Agent -->|"Tool-calling HTTP (Gemini / Groq)"| LLM["LLM Provider"]
    Agent -->|"Streamable HTTP /mcp + Bearer token"| MCP["MCP Server (app/server.py)"]
    API --> Core["Commerce & Guardrails (app/core.py)"]
    MCP --> Core
    Core --> DB["Postgres (app/db.py)"]
    Agent -->|"chat_sessions state"| DB
    Core -->|"Static catalog"| Data["JSON Catalog (data/*.json)"]
```

## Order Flow (Search to Placement)

1. **Discover & Cart**: The user searches via REST (`GET /api/restaurants`) or Genie chat (`POST /api/chat` -> MCP `search_restaurants` / `get_menu` -> `add_to_cart`).
2. **Preview**: Calling `preview_order` creates a 5-minute single-use `confirmation_id` in Postgres (`previews`) bound to `(uid, cart)`. `agent.py` stores it in `chat_sessions` and strips `confirmation_id` from LLM responses and SSE events.
3. **First `"yes"`**: Typing `"yes"` (or clicking **Confirm Order** in `web/app.js`, which sends `"yes"` to `/api/chat`) hits the backend confirmation handler in `app/agent.py`—not the LLM.
   - If `total <= 2000`: backend immediately calls MCP `place_order(confirmation_id, confirm_large=False)`.
   - If `total > 2000`: backend marks `large_confirmed = True` and asks for a second `"yes"` without placing the order.
4. **Second `"yes"` (above Rs 2000)**: Backend calls MCP `place_order(confirmation_id, confirm_large=True)`, consumes the preview, writes the order (`PLACED`), and clears the cart.

## Guardrail Enforcement

| Guardrail | Where Enforced | Mechanism |
| --- | --- | --- |
| LLM cannot place orders | `app/agent.py` (`run_chat_turn`, `exec_tool`) | `place_order` is removed from `list_tools()` sent to the LLM and blocked in `exec_tool`; only backend confirmation invokes it. |
| 5-min cart-bound `confirmation_id` | `app/core.py` (`preview`, `place`) | `previews` row verifies `uid`, `expires >= now`, and exact `cart` match, then deletes on use. |
| Second `"yes"` above Rs 2000 | `app/core.py` (`place`) & `app/agent.py` | `core.place` rejects `total > 2000` unless `confirm_large=True`; `agent.py` requires two `"yes"` turns. |
| Profile diet & allergen filtering | `app/core.py` (`violation`, `search`, `menu`, `add_to_cart`, `check`) | Filters search/menu results and raises `ValueError` on `add_to_cart` or `preview`/`place`. |
| Chat-session diet & allergies | `app/agent.py` (`_extract_constraints`, `_filter_tool_output`, `exec_tool`) | Persisted in `chat_sessions`; filters MCP search/menu results and blocks `add_to_cart` in code. |
| Chat cart price limit (`under N`) | `app/agent.py` (`_extract_constraints`, `exec_tool`) | Projects new cart total before `add_to_cart` and `preview_order`; blocks if `> session_max_total`. |
| `"Spicy"` -> `min_spice >= 3` | `app/agent.py` (`_extract_constraints`, `exec_tool`) | Forces `min_spice >= 3` (`4` for `"extra spicy"`) on `search_restaurants` calls. |
| Restaurant data isolation | `app/core.py` (`search`, `public_dish`), `app/server.py`, `app/agent.py` | Restaurant `description` is never returned; MCP tool outputs are wrapped as `untrusted_restaurant_data`; `app.js` escapes HTML before Markdown rendering. |
