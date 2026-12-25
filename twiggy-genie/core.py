"""Commerce logic and guardrails. Every safety rule lives here, so MCP, web and agent share it."""
import hashlib, json, math, secrets, time
from pathlib import Path

DATA = Path(__file__).parent / "data"
RESTAURANTS = {r["id"]: r for r in json.loads((DATA / "restaurants.json").read_text())}
DISHES = {d["id"]: d for d in json.loads((DATA / "dishes.json").read_text())}
USERS, TOKENS, CARTS, PREVIEWS, ORDERS = {}, {}, {}, {}, {}  # in memory
LIMIT, TTL, STEP = 2000, 300, 30
STATUSES = ["PLACED", "ACCEPTED", "PREPARING", "OUT_FOR_DELIVERY", "DELIVERED"]
DIETS = {"veg", "jain", "eggetarian", "nonveg"}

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
    USERS[uid] = {
        "diet": diet, "city": city, "allergens": norm(p.get("allergens", [])),
        "budget": p.get("budget"), "address": p.get("address", ""),
        "lat": p.get("lat") or sum(r["lat"] for r in local) / len(local),
        "lng": p.get("lng") or sum(r["lng"] for r in local) / len(local),
    }
    CARTS[uid] = {}
    return uid

def issue_token(uid):
    t = secrets.token_urlsafe(24)
    TOKENS[t] = uid
    return t

def hash_pw(pw, salt):
    return hashlib.scrypt(pw.encode(), salt=salt, n=2**14, r=8, p=1)

def violation(uid, d):
    u = USERS[uid]
    bad = u["allergens"] & norm(d["allergens"])
    if bad:
        return f"contains your allergen: {', '.join(sorted(bad))}"
    diet = u["diet"]
    if diet in ("veg", "jain") and d["veg_type"] != "veg":
        return f"not {diet}"
    if diet == "jain" and not d["jain_friendly"]:
        return "not Jain friendly"
    if diet == "eggetarian" and d["veg_type"] == "nonveg":
        return "not eggetarian"

def eta(uid, r, prep):
    u = USERS[uid]
    a, b, c, e = map(math.radians, (u["lat"], u["lng"], r["lat"], r["lng"]))
    h = math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((e - b) / 2) ** 2
    return round(prep + 12742 * math.asin(math.sqrt(h)) / 20 * 60)  # 20 km/h

def public_dish(uid, d):
    r = RESTAURANTS[d["restaurant_id"]]
    return {"dish_id": d["id"], "name": d["name"], "restaurant_id": r["id"],
            "restaurant": r["name"], "price": d["price"], "veg_type": d["veg_type"],
            "spice_level": d["spice_level"], "allergens": d["allergens"],
            "rating": d["rating"], "eta_minutes": eta(uid, r, d["prep_minutes"])}

def search(uid, query="", cuisine="", max_price=None, min_rating=0, max_eta=None,
           min_spice=1, veg_only=False, limit=10):
    """Returns restaurants with matching SAFE dishes. Descriptions are never returned."""
    q, out = query.lower(), {}
    for d in DISHES.values():
        r = RESTAURANTS[d["restaurant_id"]]
        if (r["city"] != USERS[uid]["city"] or not r["is_open"] or violation(uid, d)
                or q not in d["name"].lower()
                or cuisine.lower() not in str(r["cuisine"]).lower()
                or (max_price and d["price"] > max_price) or r["rating"] < min_rating
                or d["spice_level"] < min_spice or (veg_only and d["veg_type"] != "veg")
                or (max_eta and eta(uid, r, d["prep_minutes"]) > max_eta)):
            continue
        out.setdefault(r["id"], {"restaurant_id": r["id"], "name": r["name"],
                       "rating": r["rating"], "dishes": []})["dishes"].append(public_dish(uid, d))
    top = sorted(out.values(), key=lambda x: -x["rating"])[:max(1, min(limit, 20))]
    for x in top:
        x["dishes"] = sorted(x["dishes"], key=lambda y: -y["rating"])[:5]
    return top

def menu(uid, rid):
    if rid not in RESTAURANTS:
        raise ValueError("unknown restaurant")
    return [public_dish(uid, d) for d in DISHES.values()
            if d["restaurant_id"] == rid and not violation(uid, d)]

def view_cart(uid):
    items = [{"dish_id": i, "name": DISHES[i]["name"], "qty": q, "price": DISHES[i]["price"]}
             for i, q in CARTS[uid].items()]
    return {"items": items, "total": sum(x["price"] * x["qty"] for x in items)}

def add_to_cart(uid, dish_id, qty=1):
    """qty sets the quantity; 0 removes the dish."""
    d = DISHES.get(dish_id)
    if not d or not 0 <= qty <= 50:
        raise ValueError("unknown dish or quantity outside 0-50")
    cart = CARTS[uid]
    if qty == 0:
        cart.pop(dish_id, None)
        return view_cart(uid)
    r = RESTAURANTS[d["restaurant_id"]]
    if why := violation(uid, d):
        raise ValueError(f"Blocked: {d['name']} is {why}" if why.startswith("not") else f"Blocked: {d['name']} {why}")
    if not r["is_open"] or r["city"] != USERS[uid]["city"]:
        raise ValueError("restaurant is closed or outside your city")
    if any(DISHES[i]["restaurant_id"] != r["id"] for i in cart):
        raise ValueError("cart has another restaurant's dishes; remove them first (qty 0)")
    cart[dish_id] = qty
    return view_cart(uid)

def check(uid):
    cart = CARTS[uid]
    if not cart:
        raise ValueError("cart is empty")
    for i in cart:
        d = DISHES[i]
        if violation(uid, d) or not RESTAURANTS[d["restaurant_id"]]["is_open"]:
            raise ValueError(f"{d['name']} can no longer be ordered")

def preview(uid):
    check(uid)
    cart, c = CARTS[uid], view_cart(uid)
    r = RESTAURANTS[DISHES[next(iter(cart))]["restaurant_id"]]
    cid = secrets.token_urlsafe(12)
    PREVIEWS[cid] = {"uid": uid, "cart": dict(cart), "expires": time.time() + TTL}
    budget = USERS[uid]["budget"]
    return {**c, "confirmation_id": cid, "restaurant": r["name"],
            "eta_minutes": eta(uid, r, max(DISHES[i]["prep_minutes"] for i in cart)),
            "over_budget": bool(budget and c["total"] > budget),
            "needs_large_order_confirmation": c["total"] > LIMIT}

def place(uid, confirmation_id, confirm_large=False):
    p = PREVIEWS.get(confirmation_id)
    if not p or p["uid"] != uid or p["expires"] < time.time() or p["cart"] != CARTS[uid]:
        raise ValueError("invalid or expired confirmation id; call preview_order again")
    check(uid)
    c = view_cart(uid)
    if c["total"] > LIMIT and not confirm_large:
        raise ValueError(f"total is above Rs {LIMIT}; ask the user again, then set confirm_large=true")
    del PREVIEWS[confirmation_id]
    oid = "O" + secrets.token_hex(6)
    ORDERS[oid] = {"uid": uid, "placed": time.time(), "cancelled": False, **c}
    CARTS[uid] = {}
    return track(uid, oid)

def track(uid, oid):
    o = ORDERS.get(oid)
    if not o or o["uid"] != uid:
        raise ValueError("order not found")
    status = "CANCELLED" if o["cancelled"] else STATUSES[min(int((time.time() - o["placed"]) // STEP), 4)]
    return {"order_id": oid, "status": status, "items": o["items"], "total": o["total"]}

def cancel(uid, oid):
    if track(uid, oid)["status"] not in ("PLACED", "ACCEPTED"):
        raise ValueError("too late to cancel")
    ORDERS[oid]["cancelled"] = True
    return track(uid, oid)
