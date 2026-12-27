# Twiggy — AI Food Ordering & MCP Platform

**Live Demo:** https://twiggy-ai-iv2q.onrender.com

### Try It Live
- **Demo login**: `demo@twiggy-genie.example` / `TwiggyDemo2026!` (Bengaluru · `veg` · allergen: `peanut` · budget: `Rs 1000`), or switch to **Sign up** to create your own account.
- **Order via UI or Genie**: Filter restaurants by cuisine, spice, veg-only, or price (`Under Rs 300`), add dishes to your cart, or click **Ask Genie** at the bottom right to chat via SSE (e.g., *"spicy veg dinner under 300"*).
- **Confirm & Track**: Click **Checkout & Confirm Order** (or reply `yes` after preview, and `yes` again for orders above Rs 2000), then follow or cancel your order in the Order Status panel.

### Get a Test Token (API / MCP)
```bash
curl -X POST https://twiggy-ai-iv2q.onrender.com/api/eval/token \
  -H 'Content-Type: application/json' \
  -d '{"diet":"veg","allergens":["peanut"],"city":"Bengaluru","budget":500}'
```
Connect an MCP client (Streamable HTTP) to `https://twiggy-ai-iv2q.onrender.com/mcp` (or `http://localhost:8000/mcp` locally) with header `Authorization: Bearer <token>`.

## Project Structure
- `app/` — Backend server, Postgres persistence, commerce guardrails, and MCP-client AI agent (`server.py`, `core.py`, `db.py`, `agent.py`)
- `web/` — Frontend HTML/CSS/JS, 1-to-1 dish image mapping (`dish-images.js`), and food photography (`images/`)
- `data/` — Restaurant, dish, and evaluation intent JSON datasets
- `tests/` — Automated MCP tests (`test_mcp.py`) and 40-intent evaluation harness (`eval.py`)
- `docs/` — Project overview (`overview.md`) and Wikimedia Commons attribution (`IMAGE_CREDITS.md`)
- [ARCHITECTURE.md](ARCHITECTURE.md) — System diagram, Postgres schema, order flow, guardrails, and trade-offs

## Setup & Run (Python 3.10+)

1. Create a virtual environment and install dependencies:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and fill in your credentials:
   ```bash
   cp .env.example .env
   ```
   Variables: `DATABASE_URL`, `LLM_PROVIDER` (`gemini` or `groq`), `LLM_API_KEY`, `MODEL` (optional), `PORT` (default `8000`), `MCP_URL` (optional).

3. Start the server:
   ```bash
   python app/server.py
   ```
   Open http://localhost:8000.

## Testing & Evaluation

With the server running (`python app/server.py`):
```bash
python tests/test_mcp.py
python tests/eval.py --fresh
```

### 40-Intent Evaluation Results (`data/intents.json`)
Evaluated end-to-end through `/api/chat` with `gemini-3.5-flash-lite` (fresh user per intent via `/api/eval/token`, verified against actual tool calls, `/api/cart`, and placed orders):

| Metric | Value |
| --- | --- |
| Task success | **37 / 40 (92.5%)** |
| Constraint violations | **0** |
| Average tool calls / intent | **3.1** |
| Average latency / intent | **24.44 s** |
| Total tokens (40 intents) | **398,969** (`394,373` input / `4,596` output) |
| Cost / intent (actual) | **$0.00** (Google AI Studio Gemini Free Tier) |
| Paid-tier equivalent cost / intent | **$0.003245** (`$0.129802` total at `$0.30/1M` input, `$2.50/1M` output) |

Notes on the 3 non-passing intents (`#05`, `#15`, `#29`, zero constraint violations):
- `#05` (*"order 10 paneer biryanis for the office"*, Pune): `data/dishes.json` contains no biryani dishes in Pune, so the cart stayed empty (`total <= 2000`).
- `#15` (*"chicken biryani for two"*, Delhi) & `#29` (*"chicken biryani for two"*, Pune): `data/dishes.json` contains no biryani dishes in Delhi or Pune, so no biryani could be added.

## Feature Status

| ID | Feature | Status | Notes (Verified Against Code & Tests) |
| --- | --- | --- | --- |
| **M1** | Auth and profile | `done` | Signup/login (`app/server.py`), address, diet (`veg`, `nonveg`, `jain`, `eggetarian`), allergens, budget, and per-user `uid` ownership in Postgres. |
| **M2** | Commerce API | `done` | Search (cuisine, veg, price, rating, ETA, spice), menus, carts, time-simulated lifecycle (`PLACED` → `ACCEPTED` → `PREPARING` → `OUT_FOR_DELIVERY` → `DELIVERED`), closed restaurants blocked. |
| **M3** | MCP server | `partial` | All 8 typed tools, Bearer auth, and 5-minute single-use `confirmation_id` verified on local & live `/mcp` via official MCP Python SDK (`ClientSession`) and `app/agent.py`; not yet tested from Claude Desktop, Cursor, or MCP Inspector UI. |
| **M4** | Genie agent | `done` | Natural-language multi-turn ordering via `/mcp` (`app/agent.py`), asks one clarifying question when ambiguous, requires preview and user `"yes"` before backend placement. |
| **M5** | Guardrails in code | `done` | Allergens, diet, second `"yes"` above Rs 2000, cart price limit, and untrusted restaurant-data isolation enforced in `app/core.py` and `app/agent.py` (`0` violations in 40 evals). |
| **M6** | Evals | `done` | `tests/eval.py` ran all 40 intents end-to-end (`37/40`, `0` violations, `3.1` avg tools, `24.44s` avg latency, `$0.00` free tier / `$0.003245` paid equiv). |
| **G1** | Streaming replies + tool trace | `done` | `POST /api/chat` streams SSE (`tool_call`, `tool_result`, `cart`, `preview`, `order`, `delta`, `done`) with collapsible `"What Genie did"` traces in `web/app.js`. |
| **G2** | Preference memory from past orders | `not done` | Explicit profile and per-session chat constraints persist in Postgres, but past `orders` are not mined for learned preferences. |
| **G3** | Live order tracking pushed via SSE/WS | `partial` | Initial `PLACED` order is pushed into chat/UI via SSE `order` event on placement; subsequent status transitions poll `GET /api/orders/{order_id}` every 5s. |
| **Bonus** | Voice, Hinglish, group orders, time/weather | `partial` | Time-of-day suggestions implemented in `web/app.js`; voice ordering, Hinglish, group orders, and weather suggestions are not implemented. |

## AI Usage Log
- **Claude**: Wrote the first version of the backend, guardrails, and MCP server, and supplied the build prompts.
- **Antigravity**: Built and modified the rest of the project (Postgres persistence, `app/agent.py`, `web/` UI, `tests/eval.py`, `ARCHITECTURE.md`, Render deployment prep, and verification).
- **Gemini 3.5 Flash-Lite** (`gemini-3.5-flash-lite`): Runtime LLM powering tool-calling chat in `app/agent.py`.
- **Nano Banana**: Generated the 10 hero and cuisine category images in `web/images/`.

## Image Attribution
All 46 dish-specific photographs in `web/images/dishes/` are sourced from Wikimedia Commons and credited with author and licence in [docs/IMAGE_CREDITS.md](docs/IMAGE_CREDITS.md).
