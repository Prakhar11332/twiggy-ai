# Twiggy Genie: commerce backend and MCP server

## Run (Python 3.10+)
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    python server.py

## Get a test token
    curl -X POST http://localhost:8000/api/eval/token -H 'Content-Type: application/json' \
      -d '{"diet":"veg","allergens":["peanut"],"city":"Bengaluru","budget":500}'

## Connect
MCP Inspector: `npx @modelcontextprotocol/inspector`, transport Streamable HTTP,
URL `http://localhost:8000/mcp`, header `Authorization: Bearer <token>`.

## Guardrails (enforced in core.py)
Allergen and diet filtering, 5-minute single-use confirmation id tied to the cart,
second confirmation above Rs 2000, restaurant descriptions never sent to the model.

## Not done yet
Genie web app, eval script and results, persistent database, deployment.
