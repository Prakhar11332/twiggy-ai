# Twiggy — AI Food Ordering & MCP Platform

**Live Demo:** https://twiggy-ai-iv2q.onrender.com

### Try It Live
1. Open [https://twiggy-ai-iv2q.onrender.com](https://twiggy-ai-iv2q.onrender.com) and switch to **Sign up** to create an account (pick your city, diet, allergens, and optional budget).
2. Browse restaurants and dishes using the cuisine/spice/veg filters, or click **Ask Genie** at the bottom right and try a prompt like *"spicy veg dinner under 300"*.
3. Add dishes to your cart (or let Genie add them), click **Checkout & Confirm Order** (or type `yes` after the preview—and `yes` again for orders above Rs 2000), then follow the live order tracker or cancel while `PLACED` / `ACCEPTED`.

Twiggy Genie is a full-stack food discovery, ordering, and AI-assisted commerce platform built with Python, Starlette/FastMCP, Postgres, and a responsive web frontend.

## Project Structure
- `app/` — Backend server, Postgres persistence, commerce guardrails, and MCP-client AI agent
- `web/` — Frontend HTML/CSS/JS and dish photography assets
- `data/` — Restaurant, dish, and evaluation intent JSON datasets
- `tests/` — Automated MCP end-to-end test suite
- `docs/` — Architecture and guardrail documentation

## Setup & Run (Python 3.10+)

1. Create a virtual environment and install dependencies:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Configure `.env` in the repository root with:
   - `DATABASE_URL` — Postgres connection string
   - `LLM_PROVIDER` — `gemini` or `groq`
   - `LLM_API_KEY` — Provider API key
   - `MODEL` — Optional model override (defaults: `gemini-3.5-flash-lite` / `llama-3.3-70b-versatile`)

3. Start the server:
   ```bash
   python app/server.py
   ```
   Open http://localhost:8000 in your browser.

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
- `#05` (*"order 10 paneer biryanis for the office"*, Pune): `data/dishes.json` contains no biryani dishes in Pune, so the agent left the cart empty (`total <= 2000`).
- `#15` (*"chicken biryani for two"*, Delhi) & `#29` (*"chicken biryani for two"*, Pune): `data/dishes.json` contains no biryani dishes in Delhi or Pune, so no biryani could be added to the cart.

### Quick Token for MCP Inspector
```bash
curl -X POST http://localhost:8000/api/eval/token \
  -H 'Content-Type: application/json' \
  -d '{"diet":"veg","allergens":["peanut"],"city":"Bengaluru","budget":500}'
```
Connect MCP Inspector to `http://localhost:8000/mcp` (Streamable HTTP) with header `Authorization: Bearer <token>`.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/overview.md](docs/overview.md) for architecture and guardrail details.
