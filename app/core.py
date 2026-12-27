"""Commerce logic and guardrails. Every safety rule lives here, so MCP, web and agent share it."""
import hashlib, json, math, secrets, time
from pathlib import Path
from psycopg.types.json import Jsonb

try:
    from app import db
except ImportError:
    import db

DATA = Path(__file__).resolve().parent.parent / "data"
RESTAURANTS = {r["id"]: r for r in json.loads((DATA / "restaurants.json").read_text())}
DISHES = {d["id"]: d for d in json.loads((DATA / "dishes.json").read_text())}
LIMIT, TTL, STEP = 2000, 300, 30
STATUSES = ["PLACED", "ACCEPTED", "PREPARING", "OUT_FOR_DELIVERY", "DELIVERED"]
DIETS = {"veg", "jain", "eggetarian", "nonveg"}
_UNSET = object()

db.init_db()


def norm(items):
    return {str(a).strip().lower().replace(" ", "_") for a in items}


def create_user(p: dict) -> str:
    diet, city = p.get("diet"), p.get("city")
    if diet not in DIETS:
        raise ValueError("diet must be veg, jain, eggetarian or nonveg")
    local = [r for r in RESTAURANTS.values() if r["city"] == city]
    if not local:
        raise ValueError("unknown city")
    uid = secrets.token_hex(8)
    allergens = sorted(norm(p.get("allergens", [])))
    budget = p.get("budget")
    address = p.get("address", "")
    lat = p.get("lat") or sum(r["lat"] for r in local) / len(local)
    lng = p.get("lng") or sum(r["lng"] for r in local) / len(local)
    with db.get_conn() as conn:
        conn.execute(
            "INSERT INTO users (uid, diet, city, allergens, budget, address, lat, lng) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (uid, diet, city, Jsonb(allergens), budget, address, lat, lng),
        )
    return uid


def get_profile(uid: str) -> dict:
    with db.get_conn() as conn:
        u = conn.execute(
            "SELECT uid, diet, city, allergens, budget, address, lat, lng FROM users WHERE uid = %s",
            (uid,),
        ).fetchone()
    if not u:
        raise ValueError("user not found")
    return dict(u)


def update_profile(uid: str, address=_UNSET, diet=_UNSET, allergens=_UNSET, budget=_UNSET) -> dict:
    u = get_profile(uid)
    if diet is not _UNSET:
        if diet not in DIETS:
            raise ValueError("diet must be veg, jain, eggetarian or nonveg")
        u["diet"] = diet
    if allergens is not _UNSET:
        if not isinstance(allergens, list):
            raise ValueError("allergens must be a list")
        u["allergens"] = sorted(norm(allergens))
    if address is not _UNSET:
        u["address"] = str(address)
    if budget is not _UNSET:
        if budget is not None:
            budget = float(budget)
            if budget < 0:
                raise ValueError("budget must be non-negative")
        u["budget"] = budget
    with db.get_conn() as conn:
        conn.execute(
            "UPDATE users SET diet = %s, allergens = %s, budget = %s, address = %s WHERE uid = %s",
            (u["diet"], Jsonb(u["allergens"]), u["budget"], u["address"], uid),
        )
    return u


def issue_token(uid: str) -> str:
    t = secrets.token_urlsafe(24)
    with db.get_conn() as conn:
        conn.execute("INSERT INTO tokens (token, uid) VALUES (%s, %s)", (t, uid))
    return t


def resolve_token(token: str) -> str | None:
    if not token:
        return None
    with db.get_conn() as conn:
        row = conn.execute("SELECT uid FROM tokens WHERE token = %s", (token,)).fetchone()
    return row["uid"] if row else None


def hash_pw(pw, salt):
    return hashlib.scrypt(pw.encode(), salt=salt, n=2**14, r=8, p=1)


def create_account(email: str, password: str, profile: dict) -> str:
    email = email.lower()
    if len(password) < 8:
        raise ValueError("email taken or password under 8 characters")
    with db.get_conn() as conn:
        if conn.execute("SELECT 1 FROM accounts WHERE email = %s", (email,)).fetchone():
            raise ValueError("email taken or password under 8 characters")
    uid = create_user(profile)
    salt = secrets.token_bytes(16)
    digest = hash_pw(password, salt)
    with db.get_conn() as conn:
        conn.execute(
            "INSERT INTO accounts (email, salt, pw_hash, uid) VALUES (%s, %s, %s, %s)",
            (email, salt, digest, uid),
        )
    return issue_token(uid)


def authenticate_account(email: str, password: str) -> str | None:
    with db.get_conn() as conn:
        row = conn.execute(
            "SELECT salt, pw_hash, uid FROM accounts WHERE email = %s",
            (email.lower(),),
        ).fetchone()
    if not row:
        return None
    if secrets.compare_digest(hash_pw(password, bytes(row["salt"])), bytes(row["pw_hash"])):
        return issue_token(row["uid"])
    return None


def violation(u: dict, d: dict):
    bad = set(u["allergens"]) & norm(d["allergens"])
    if bad:
        return f"contains your allergen: {', '.join(sorted(bad))}"
    diet = u["diet"]
    if diet in ("veg", "jain") and d["veg_type"] != "veg":
        return f"not {diet}"
    if diet == "jain" and not d["jain_friendly"]:
        return "not Jain friendly"
    if diet == "eggetarian" and d["veg_type"] == "nonveg":
        return "not eggetarian"


def eta(u: dict, r: dict, prep: int) -> int:
    a, b, c, e = map(math.radians, (u["lat"], u["lng"], r["lat"], r["lng"]))
    h = math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((e - b) / 2) ** 2
    return round(prep + 12742 * math.asin(math.sqrt(h)) / 20 * 60)  # 20 km/h


def public_dish(u: dict, d: dict) -> dict:
    r = RESTAURANTS[d["restaurant_id"]]
    return {"dish_id": d["id"], "name": d["name"], "restaurant_id": r["id"],
            "restaurant": r["name"], "price": d["price"], "veg_type": d["veg_type"],
            "spice_level": d["spice_level"], "allergens": d["allergens"],
            "rating": d["rating"], "eta_minutes": eta(u, r, d["prep_minutes"])}


def search(uid, query="", cuisine="", max_price=None, min_rating=0, max_eta=None,
           min_spice=1, veg_only=False, limit=10):
    """Returns restaurants with matching SAFE dishes. Descriptions are never returned."""
    u = get_profile(uid)
    q, out = query.lower(), {}
    for d in DISHES.values():
        r = RESTAURANTS[d["restaurant_id"]]
        if (r["city"] != u["city"] or not r["is_open"] or violation(u, d)
                or q not in d["name"].lower()
                or cuisine.lower() not in str(r["cuisine"]).lower()
                or (max_price and d["price"] > max_price) or r["rating"] < min_rating
                or d["spice_level"] < min_spice or (veg_only and d["veg_type"] != "veg")
                or (max_eta and eta(u, r, d["prep_minutes"]) > max_eta)):
            continue
        out.setdefault(r["id"], {"restaurant_id": r["id"], "name": r["name"],
                       "rating": r["rating"], "dishes": []})["dishes"].append(public_dish(u, d))
    top = sorted(out.values(), key=lambda x: -x["rating"])[:max(1, min(limit, 20))]
    for x in top:
        x["dishes"] = sorted(x["dishes"], key=lambda y: -y["rating"])[:5]
    return top


def menu(uid, rid):
    if rid not in RESTAURANTS:
        raise ValueError("unknown restaurant")
    u = get_profile(uid)
    return [public_dish(u, d) for d in DISHES.values()
            if d["restaurant_id"] == rid and not violation(u, d)]


def _cart_map(uid: str) -> dict[str, int]:
    with db.get_conn() as conn:
        rows = conn.execute("SELECT dish_id, qty FROM carts WHERE uid = %s ORDER BY dish_id", (uid,)).fetchall()
    return {r["dish_id"]: r["qty"] for r in rows}


def view_cart(uid):
    cart = _cart_map(uid)
    items = [{"dish_id": i, "name": DISHES[i]["name"], "qty": q, "price": DISHES[i]["price"]}
             for i, q in cart.items()]
    return {"items": items, "total": sum(x["price"] * x["qty"] for x in items)}


def add_to_cart(uid, dish_id, qty=1):
    """qty sets the quantity; 0 removes the dish."""
    d = DISHES.get(dish_id)
    if not d or not 0 <= qty <= 50:
        raise ValueError("unknown dish or quantity outside 0-50")
    if qty == 0:
        with db.get_conn() as conn:
            conn.execute("DELETE FROM carts WHERE uid = %s AND dish_id = %s", (uid, dish_id))
        return view_cart(uid)
    u = get_profile(uid)
    r = RESTAURANTS[d["restaurant_id"]]
    if why := violation(u, d):
        raise ValueError(f"Blocked: {d['name']} is {why}" if why.startswith("not") else f"Blocked: {d['name']} {why}")
    if not r["is_open"] or r["city"] != u["city"]:
        raise ValueError("restaurant is closed or outside your city")
    cart = _cart_map(uid)
    if any(DISHES[i]["restaurant_id"] != r["id"] for i in cart):
        raise ValueError("cart has another restaurant's dishes; remove them first (qty 0)")
    with db.get_conn() as conn:
        conn.execute(
            "INSERT INTO carts (uid, dish_id, qty) VALUES (%s, %s, %s) "
            "ON CONFLICT (uid, dish_id) DO UPDATE SET qty = EXCLUDED.qty",
            (uid, dish_id, qty),
        )
    return view_cart(uid)


def check(uid, u=None, cart=None):
    u = u or get_profile(uid)
    cart = cart if cart is not None else _cart_map(uid)
    if not cart:
        raise ValueError("cart is empty")
    for i in cart:
        d = DISHES[i]
        if violation(u, d) or not RESTAURANTS[d["restaurant_id"]]["is_open"]:
            raise ValueError(f"{d['name']} can no longer be ordered")


def preview(uid):
    u = get_profile(uid)
    cart = _cart_map(uid)
    check(uid, u, cart)
    c = view_cart(uid)
    r = RESTAURANTS[DISHES[next(iter(cart))]["restaurant_id"]]
    cid = secrets.token_urlsafe(12)
    with db.get_conn() as conn:
        conn.execute(
            "INSERT INTO previews (confirmation_id, uid, cart, expires) VALUES (%s, %s, %s, %s)",
            (cid, uid, Jsonb(cart), time.time() + TTL),
        )
    budget = u["budget"]
    return {**c, "confirmation_id": cid, "restaurant": r["name"],
            "eta_minutes": eta(u, r, max(DISHES[i]["prep_minutes"] for i in cart)),
            "over_budget": bool(budget and c["total"] > budget),
            "needs_large_order_confirmation": c["total"] > LIMIT}


def place(uid, confirmation_id, confirm_large=False):
    with db.get_conn() as conn:
        p = conn.execute(
            "SELECT uid, cart, expires FROM previews WHERE confirmation_id = %s",
            (confirmation_id,),
        ).fetchone()
    u = get_profile(uid)
    cart = _cart_map(uid)
    if not p or p["uid"] != uid or p["expires"] < time.time() or p["cart"] != cart:
        raise ValueError("invalid or expired confirmation id; call preview_order again")
    check(uid, u, cart)
    c = view_cart(uid)
    if c["total"] > LIMIT and not confirm_large:
        raise ValueError(f"total is above Rs {LIMIT}; ask the user again, then set confirm_large=true")
    oid = "O" + secrets.token_hex(6)
    with db.get_conn() as conn:
        conn.execute("DELETE FROM previews WHERE confirmation_id = %s", (confirmation_id,))
        conn.execute(
            "INSERT INTO orders (order_id, uid, placed, cancelled, items, total) VALUES (%s, %s, %s, %s, %s, %s)",
            (oid, uid, time.time(), False, Jsonb(c["items"]), c["total"]),
        )
        conn.execute("DELETE FROM carts WHERE uid = %s", (uid,))
    return track(uid, oid)


def track(uid, oid):
    with db.get_conn() as conn:
        o = conn.execute(
            "SELECT uid, placed, cancelled, items, total FROM orders WHERE order_id = %s",
            (oid,),
        ).fetchone()
    if not o or o["uid"] != uid:
        raise ValueError("order not found")
    status = "CANCELLED" if o["cancelled"] else STATUSES[min(int((time.time() - o["placed"]) // STEP), 4)]
    return {"order_id": oid, "status": status, "items": o["items"], "total": o["total"]}


def cancel(uid, oid):
    if track(uid, oid)["status"] not in ("PLACED", "ACCEPTED"):
        raise ValueError("too late to cancel")
    with db.get_conn() as conn:
        conn.execute("UPDATE orders SET cancelled = TRUE WHERE order_id = %s AND uid = %s", (oid, uid))
    return track(uid, oid)
