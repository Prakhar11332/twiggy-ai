# Twiggy — AI Food Ordering & MCP Platform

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

## Testing

With the server running:
```bash
python tests/test_mcp.py
```

### Quick Token for MCP Inspector
```bash
curl -X POST http://localhost:8000/api/eval/token \
  -H 'Content-Type: application/json' \
  -d '{"diet":"veg","allergens":["peanut"],"city":"Bengaluru","budget":500}'
```
Connect MCP Inspector to `http://localhost:8000/mcp` (Streamable HTTP) with header `Authorization: Bearer <token>`.

See [docs/overview.md](docs/overview.md) for architecture and guardrail details.
