"""Remote MCP server (Streamable HTTP at /mcp) plus auth, REST, and Genie web app."""
import json
import mimetypes
import os
from pathlib import Path
import uvicorn
from pydantic import BaseModel
from mcp.server.fastmcp import FastMCP, Context
from starlette.responses import HTMLResponse, JSONResponse, Response, StreamingResponse

try:
    from app import agent, core
except ImportError:
    import agent, core

mcp = FastMCP(
    "twiggy",
    host="0.0.0.0",
    port=int(os.getenv("PORT", 8000)),
    stateless_http=True,
    json_response=True,
)


class Dish(BaseModel):
    dish_id: str; name: str; restaurant_id: str; restaurant: str; price: float
    veg_type: str; spice_level: int; allergens: list[str]; rating: float; eta_minutes: int


class Restaurant(BaseModel):
    restaurant_id: str; name: str; rating: float; dishes: list[Dish]


class Item(BaseModel):
    dish_id: str; name: str; qty: int; price: float


class Cart(BaseModel):
    items: list[Item]; total: float


class Preview(Cart):
    confirmation_id: str; restaurant: str; eta_minutes: int
    over_budget: bool; needs_large_order_confirmation: bool


class Order(Cart):
    order_id: str; status: str


def user(ctx: Context) -> str:
    auth = ctx.request_context.request.headers.get("authorization", "")
    uid = core.resolve_token(auth.removeprefix("Bearer ").strip())
    if not uid:
        raise ValueError("unauthorized")
    return uid


def auth_user(req) -> str | None:
    auth = req.headers.get("authorization", "")
    if not auth.startswith("Bearer "):
        return None
    return core.resolve_token(auth.removeprefix("Bearer ").strip())


@mcp.tool()
def search_restaurants(ctx: Context, query: str = "", cuisine: str = "", max_price: float | None = None,
        min_rating: float = 0, max_eta: int | None = None, min_spice: int = 1,
        veg_only: bool = False, limit: int = 10) -> list[Restaurant]:
    """Search open restaurants in the user's city. query matches dish names. Results are already diet and allergen safe."""
    return core.search(user(ctx), query, cuisine, max_price, min_rating, max_eta, min_spice, veg_only, limit)


@mcp.tool()
def get_menu(ctx: Context, restaurant_id: str) -> list[Dish]:
    """Menu of one restaurant, filtered to dishes safe for this user."""
    return core.menu(user(ctx), restaurant_id)


@mcp.tool()
def add_to_cart(ctx: Context, dish_id: str, quantity: int = 1) -> Cart:
    """Set a dish's quantity in the cart (0 removes it)."""
    return core.add_to_cart(user(ctx), dish_id, quantity)


@mcp.tool()
def view_cart(ctx: Context) -> Cart:
    """Show the cart."""
    return core.view_cart(user(ctx))


@mcp.tool()
def preview_order(ctx: Context) -> Preview:
    """Preview the order and get a confirmation id (valid 5 minutes). Show this to the user and wait for yes."""
    return core.preview(user(ctx))


@mcp.tool()
def place_order(ctx: Context, confirmation_id: str, confirm_large: bool = False) -> Order:
    """Place the order only after the user says yes. confirm_large needs a second yes for totals above Rs 2000."""
    return core.place(user(ctx), confirmation_id, confirm_large)


@mcp.tool()
def track_order(ctx: Context, order_id: str) -> Order:
    """Current order status."""
    return core.track(user(ctx), order_id)


@mcp.tool()
def cancel_order(ctx: Context, order_id: str) -> Order:
    """Cancel an order that is still PLACED or ACCEPTED."""
    return core.cancel(user(ctx), order_id)


def error(msg, code=400):
    return JSONResponse({"error": msg}, status_code=code)


@mcp.custom_route("/api/eval/token", methods=["POST"])
async def eval_token(req):
    try:
        return JSONResponse({"token": core.issue_token(core.create_user(await req.json()))})
    except (ValueError, TypeError, AttributeError) as e:
        return error(str(e))


@mcp.custom_route("/api/signup", methods=["POST"])
async def signup(req):
    try:
        b = await req.json()
        token = core.create_account(b["email"], b["password"], b["profile"])
        return JSONResponse({"token": token})
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        return error(str(e))


@mcp.custom_route("/api/login", methods=["POST"])
async def login(req):
    try:
        b = await req.json()
        token = core.authenticate_account(b["email"], b["password"])
        if token:
            return JSONResponse({"token": token})
    except (ValueError, KeyError, TypeError, AttributeError):
        pass
    return error("wrong email or password", 401)


@mcp.custom_route("/api/restaurants", methods=["GET"])
async def rest_search(req):
    uid = auth_user(req)
    if not uid:
        return error("unauthorized", 401)
    try:
        p = req.query_params
        max_price = float(p["max_price"]) if p.get("max_price") else None
        min_rating = float(p["min_rating"]) if p.get("min_rating") else 0
        max_eta = int(p["max_eta"]) if p.get("max_eta") else None
        min_spice = int(p["min_spice"]) if p.get("min_spice") else 1
        veg_only = p.get("veg_only", "").lower() in ("1", "true", "yes")
        limit = int(p["limit"]) if p.get("limit") else 10
        results = core.search(
            uid, p.get("query", ""), p.get("cuisine", ""),
            max_price, min_rating, max_eta, min_spice, veg_only, limit,
        )
        for r in results:
            meta = core.RESTAURANTS.get(r["restaurant_id"], {})
            r["cuisine"] = meta.get("cuisine", "")
            r["price_band"] = meta.get("price_band")
            r["open_hours"] = meta.get("open_hours", "")
        return JSONResponse(results)
    except ValueError as e:
        return error(str(e))


@mcp.custom_route("/api/restaurants/{restaurant_id}/menu", methods=["GET"])
async def rest_menu(req):
    uid = auth_user(req)
    if not uid:
        return error("unauthorized", 401)
    try:
        return JSONResponse(core.menu(uid, req.path_params["restaurant_id"]))
    except ValueError as e:
        return error(str(e))


@mcp.custom_route("/api/cart", methods=["GET", "POST"])
async def rest_cart(req):
    uid = auth_user(req)
    if not uid:
        return error("unauthorized", 401)
    try:
        if req.method == "GET":
            return JSONResponse(core.view_cart(uid))
        b = await req.json()
        return JSONResponse(core.add_to_cart(uid, b["dish_id"], int(b.get("quantity", 1))))
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        return error(str(e))


@mcp.custom_route("/api/orders/preview", methods=["POST"])
async def rest_preview(req):
    uid = auth_user(req)
    if not uid:
        return error("unauthorized", 401)
    try:
        return JSONResponse(core.preview(uid))
    except ValueError as e:
        return error(str(e))


@mcp.custom_route("/api/orders", methods=["POST"])
async def rest_place(req):
    uid = auth_user(req)
    if not uid:
        return error("unauthorized", 401)
    try:
        b = await req.json()
        return JSONResponse(core.place(uid, b["confirmation_id"], bool(b.get("confirm_large", False))))
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        return error(str(e))


@mcp.custom_route("/api/orders/{order_id}", methods=["GET"])
async def rest_track(req):
    uid = auth_user(req)
    if not uid:
        return error("unauthorized", 401)
    try:
        return JSONResponse(core.track(uid, req.path_params["order_id"]))
    except ValueError as e:
        return error(str(e))


@mcp.custom_route("/api/orders/{order_id}/cancel", methods=["POST"])
async def rest_cancel(req):
    uid = auth_user(req)
    if not uid:
        return error("unauthorized", 401)
    try:
        return JSONResponse(core.cancel(uid, req.path_params["order_id"]))
    except ValueError as e:
        return error(str(e))


@mcp.custom_route("/api/profile", methods=["GET", "PATCH", "PUT"])
async def rest_profile(req):
    uid = auth_user(req)
    if not uid:
        return error("unauthorized", 401)
    try:
        if req.method == "GET":
            return JSONResponse(core.get_profile(uid))
        b = await req.json()
        if not isinstance(b, dict):
            return error("profile payload must be a JSON object")
        kwargs = {k: b[k] for k in ("address", "diet", "allergens", "budget") if k in b}
        return JSONResponse(core.update_profile(uid, **kwargs))
    except (ValueError, TypeError, AttributeError) as e:
        return error(str(e))


WEB_DIR = (Path(__file__).resolve().parent.parent / "web").resolve()


@mcp.custom_route("/health", methods=["GET"])
async def health(req):
    return JSONResponse({"status": "ok"})


@mcp.custom_route("/", methods=["GET"])
async def index(req):
    return HTMLResponse((WEB_DIR / "index.html").read_text())


@mcp.custom_route("/web/{file_path:path}", methods=["GET"])
async def web_assets(req):
    rel = req.path_params.get("file_path", "")
    target = (WEB_DIR / rel).resolve()
    if not str(target).startswith(str(WEB_DIR)) or not target.is_file():
        return error("not found", 404)
    ctype, _ = mimetypes.guess_type(str(target))
    return Response(target.read_bytes(), media_type=ctype or "application/octet-stream")


@mcp.custom_route("/api/chat", methods=["POST"])
async def chat(req):
    uid = auth_user(req)
    if not uid:
        return error("unauthorized", 401)
    token = req.headers.get("authorization", "").removeprefix("Bearer ").strip()
    try:
        b = await req.json()
        message = str(b.get("message", "")).strip()
        session_id = str(b.get("session_id", "")).strip() or f"default-{uid}"
        if not message:
            return error("message is required")
    except (ValueError, TypeError, AttributeError) as e:
        return error(str(e))

    async def event_stream():
        try:
            async for chunk in agent.run_chat_turn(uid, token, session_id, message):
                yield chunk
        except Exception as e:
            msg = str(e.exceptions[0]) if isinstance(e, BaseExceptionGroup) and e.exceptions else str(e)
            yield f"event: error\ndata: {json.dumps({'error': msg})}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


app = mcp.streamable_http_app()

if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.getenv("PORT", 8000)),
        proxy_headers=True,
        forwarded_allow_ips="*",
    )
