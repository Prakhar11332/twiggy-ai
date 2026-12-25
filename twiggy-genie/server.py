"""Remote MCP server (Streamable HTTP at /mcp) plus auth endpoints."""
import os, secrets
import uvicorn
from pydantic import BaseModel
from mcp.server.fastmcp import FastMCP, Context
from starlette.responses import JSONResponse
import core

mcp = FastMCP("twiggy", host="0.0.0.0", stateless_http=True, json_response=True)
ACCOUNTS = {}  # email -> (salt, hash, uid)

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
    uid = core.TOKENS.get(auth.removeprefix("Bearer "))
    if not uid:
        raise ValueError("unauthorized")
    return uid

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
        email, pw = b["email"].lower(), b["password"]
        if email in ACCOUNTS or len(pw) < 8:
            return error("email taken or password under 8 characters")
        uid, salt = core.create_user(b["profile"]), secrets.token_bytes(16)
        ACCOUNTS[email] = (salt, core.hash_pw(pw, salt), uid)
        return JSONResponse({"token": core.issue_token(uid)})
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        return error(str(e))

@mcp.custom_route("/api/login", methods=["POST"])
async def login(req):
    try:
        b = await req.json()
        salt, digest, uid = ACCOUNTS[b["email"].lower()]
        if secrets.compare_digest(core.hash_pw(b["password"], salt), digest):
            return JSONResponse({"token": core.issue_token(uid)})
    except (ValueError, KeyError, TypeError, AttributeError):
        pass
    return error("wrong email or password", 401)

app = mcp.streamable_http_app()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8000)))
