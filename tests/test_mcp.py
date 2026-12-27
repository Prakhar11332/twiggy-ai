"""End-to-end MCP test suite using the official MCP Python SDK client."""
import asyncio
import json
import sys
from pathlib import Path
import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

BASE_URL = "http://localhost:8000"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
TIMEOUT_SECONDS = 15.0


def parse_tool_result(res):
    if res.isError:
        text = " ".join(c.text for c in res.content if hasattr(c, "text"))
        raise RuntimeError(text)
    if res.structuredContent is not None:
        return res.structuredContent
    texts = [c.text for c in res.content if hasattr(c, "text")]
    if len(texts) == 1:
        try:
            return json.loads(texts[0])
        except json.JSONDecodeError:
            return texts[0]
    return [json.loads(t) for t in texts]


async def call_tool(session: ClientSession, name: str, args: dict):
    return await asyncio.wait_for(session.call_tool(name, args), timeout=TIMEOUT_SECONDS)


async def main() -> int:
    results: list[tuple[str, bool, str]] = []

    def record(name: str, passed: bool, detail: str = ""):
        results.append((name, passed, detail))
        status = "PASS" if passed else "FAIL"
        suffix = f" - {detail}" if detail else ""
        print(f"[{status}] {name}{suffix}")

    dishes = json.loads((DATA_DIR / "dishes.json").read_text())
    restaurants = {r["id"]: r for r in json.loads((DATA_DIR / "restaurants.json").read_text())}
    peanut_dish = next(
        d for d in dishes
        if "peanut" in [a.lower().replace(" ", "_") for a in d["allergens"]]
        and restaurants[d["restaurant_id"]]["city"] == "Bengaluru"
        and restaurants[d["restaurant_id"]]["is_open"]
    )

    token = None
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as http:
            resp = await http.post(
                f"{BASE_URL}/api/eval/token",
                json={"diet": "veg", "allergens": ["peanut"], "city": "Bengaluru", "budget": 500},
            )
            resp.raise_for_status()
            token = resp.json()["token"]
        record("eval_token", bool(token), "issued token")
    except Exception as e:
        record("eval_token", False, str(e))
        return 1

    headers = {"Authorization": f"Bearer {token}"}
    async with httpx.AsyncClient(headers=headers, timeout=TIMEOUT_SECONDS) as auth_http:
        async with streamable_http_client(f"{BASE_URL}/mcp", http_client=auth_http) as (read, write, _):
            async with ClientSession(read, write) as session:
                await asyncio.wait_for(session.initialize(), timeout=TIMEOUT_SECONDS)

                first_rest = None
                dish = None

                # 1. search_restaurants
                try:
                    raw = parse_tool_result(await call_tool(session, "search_restaurants", {"query": "", "limit": 5}))
                    rest_list = raw.get("result", raw) if isinstance(raw, dict) else raw
                    assert len(rest_list) > 0
                    for r in rest_list:
                        for d in r["dishes"]:
                            assert "peanut" not in [a.lower() for a in d["allergens"]]
                    first_rest = rest_list[0]
                    record("search_restaurants", True, f"{len(rest_list)} restaurants, first={first_rest['name']}")
                except Exception as e:
                    record("search_restaurants", False, str(e))

                # 2. get_menu
                try:
                    assert first_rest is not None, "no restaurant from search"
                    raw = parse_tool_result(await call_tool(session, "get_menu", {"restaurant_id": first_rest["restaurant_id"]}))
                    menu_list = raw.get("result", raw) if isinstance(raw, dict) else raw
                    assert len(menu_list) > 0
                    for d in menu_list:
                        assert "peanut" not in [a.lower() for a in d["allergens"]]
                    dish = menu_list[0]
                    record("get_menu", True, f"{len(menu_list)} safe dishes, first={dish['name']}")
                except Exception as e:
                    record("get_menu", False, str(e))

                # 3. allergen_blocked
                try:
                    res = await call_tool(session, "add_to_cart", {"dish_id": peanut_dish["id"], "quantity": 1})
                    assert res.isError, "expected allergen dish to be blocked"
                    record("allergen_blocked", True, res.content[0].text)
                except Exception as e:
                    record("allergen_blocked", False, str(e))

                # 4. add_to_cart
                cart_res = None
                try:
                    assert dish is not None, "no safe dish from menu"
                    cart_res = parse_tool_result(await call_tool(session, "add_to_cart", {"dish_id": dish["dish_id"], "quantity": 1}))
                    assert len(cart_res["items"]) == 1 and cart_res["items"][0]["qty"] == 1
                    record("add_to_cart", True, f"total={cart_res['total']}")
                except Exception as e:
                    record("add_to_cart", False, str(e))

                # 5. view_cart
                try:
                    view_res = parse_tool_result(await call_tool(session, "view_cart", {}))
                    assert view_res == cart_res
                    record("view_cart", True, f"items={len(view_res['items'])}, total={view_res['total']}")
                except Exception as e:
                    record("view_cart", False, str(e))

                # 6. preview_order
                cid = None
                try:
                    preview_res = parse_tool_result(await call_tool(session, "preview_order", {}))
                    cid = preview_res["confirmation_id"]
                    assert cid and preview_res["needs_large_order_confirmation"] is False
                    record("preview_order", True, f"cid={cid}")
                except Exception as e:
                    record("preview_order", False, str(e))

                # 7. invalid_confirmation_id
                try:
                    bad = await call_tool(session, "place_order", {"confirmation_id": "invalid_cid_123"})
                    assert bad.isError, "expected invalid confirmation_id to fail"
                    record("invalid_confirmation_id", True, bad.content[0].text)
                except Exception as e:
                    record("invalid_confirmation_id", False, str(e))

                # 8. place_order
                oid = None
                try:
                    assert cid is not None, "no confirmation_id from preview"
                    order_res = parse_tool_result(await call_tool(session, "place_order", {"confirmation_id": cid}))
                    oid = order_res["order_id"]
                    assert order_res["status"] == "PLACED"
                    record("place_order", True, f"order_id={oid}, status={order_res['status']}")
                except Exception as e:
                    record("place_order", False, str(e))

                # 9. track_order
                try:
                    assert oid is not None, "no order_id from place_order"
                    track_res = parse_tool_result(await call_tool(session, "track_order", {"order_id": oid}))
                    assert track_res["order_id"] == oid
                    record("track_order", True, f"status={track_res['status']}")
                except Exception as e:
                    record("track_order", False, str(e))

                # 10. cancel_order
                try:
                    assert oid is not None, "no order_id from place_order"
                    cancel_res = parse_tool_result(await call_tool(session, "cancel_order", {"order_id": oid}))
                    assert cancel_res["status"] == "CANCELLED"
                    record("cancel_order", True, f"status={cancel_res['status']}")
                except Exception as e:
                    record("cancel_order", False, str(e))

                # 11. large_order_confirm_large
                try:
                    assert dish is not None, "no safe dish from menu"
                    qty = int(2001 // dish["price"]) + 1
                    large_cart = parse_tool_result(await call_tool(session, "add_to_cart", {"dish_id": dish["dish_id"], "quantity": qty}))
                    assert large_cart["total"] > 2000
                    lp = parse_tool_result(await call_tool(session, "preview_order", {}))
                    assert lp["needs_large_order_confirmation"] is True
                    lcid = lp["confirmation_id"]
                    blocked = await call_tool(session, "place_order", {"confirmation_id": lcid, "confirm_large": False})
                    assert blocked.isError, "expected large order without confirm_large to fail"
                    placed = parse_tool_result(await call_tool(session, "place_order", {"confirmation_id": lcid, "confirm_large": True}))
                    assert placed["status"] == "PLACED"
                    record("large_order_confirm_large", True, f"total={large_cart['total']}, order_id={placed['order_id']}")
                except Exception as e:
                    record("large_order_confirm_large", False, str(e))

    failed = [r for r in results if not r[1]]
    print(f"\nSummary: {len(results) - len(failed)}/{len(results)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
