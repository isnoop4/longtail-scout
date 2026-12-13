#!/usr/bin/env python3
"""Longtail Scout CLI agent: screens Solana new/trending pools with CoinGecko
onchain data (GeckoTerminal), scores them with explainable rules, prints a brief.
Stdlib only. Read-only. Usage: python3 agent.py [new_pools|trending_pools] [--watch SECONDS]
Optional COINGECKO_API_KEY env (demo/Analyst) is sent as x-cg-demo-api-key to
api.coingecko.com for the Solana-ecosystem benchmark; never required.
"""
import json, os, sys, time, urllib.request
from datetime import datetime, timezone

def get(url, headers=None):
    req = urllib.request.Request(url, headers={"accept": "application/json", **(headers or {})})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

def score(a):
    liq = float(a.get("reserve_in_usd") or 0); vol = float((a.get("volume_usd") or {}).get("h24") or 0)
    fdv = float(a.get("fdv_usd") or 0); tx = (a.get("transactions") or {}).get("h24") or {}
    buys, sells, traders = tx.get("buys", 0), tx.get("sells", 0), tx.get("unique_traders", 0)
    chg = float((a.get("price_change_percentage") or {}).get("h24") or 0)
    age_h = (datetime.now(timezone.utc) - datetime.fromisoformat(a["pool_created_at"].replace("Z", "+00:00"))).total_seconds() / 3600
    s, reasons = 50, []
    def add(d, m): 
        nonlocal s; s += d; reasons.append(("▲ " if d >= 0 else "▼ ") + m)
    if liq >= 50000: add(18, f"deep liquidity ${liq:,.0f}")
    elif liq >= 10000: add(10, f"liquidity ${liq:,.0f}")
    elif liq >= 2000: add(2, f"thin liquidity ${liq:,.0f}")
    else: add(-22, f"very thin liquidity ${liq:,.0f} — exit risk")
    vl = vol / liq if liq else 0
    if vl >= 2: add(10, f"volume/liquidity {vl:.1f}x — real turnover")
    elif vl >= 0.5: add(5, f"volume/liquidity {vl:.2f}x")
    elif vol > 0: add(-6, f"volume/liquidity only {vl:.2f}x — quiet pool")
    else: add(-14, "no 24h volume")
    if traders >= 200: add(10, f"{traders} unique traders 24h")
    elif traders >= 50: add(5, f"{traders} unique traders 24h")
    elif traders < 10: add(-12, f"only {traders} unique traders — easily moved")
    if buys + sells >= 20 and buys / (buys + sells) >= 0.6: add(6, f"buy pressure {buys/(buys+sells):.0%}")
    elif buys + sells >= 20 and buys / (buys + sells) <= 0.35: add(-8, f"sell pressure {sells/(buys+sells):.0%}")
    if fdv and liq and fdv / liq > 200: add(-12, f"FDV/liquidity {fdv/liq:.0f}x — valuation ahead of exit depth")
    elif fdv and liq and fdv / liq < 30: add(5, f"FDV/liquidity {fdv/liq:.0f}x — grounded")
    if age_h < 1: add(-8, f"pool only {max(1,int(age_h*60))} min old — unproven")
    elif age_h > 72: add(5, f"pool survived {int(age_h/24)} days")
    if chg > 500: add(-10, f"+{chg:.0f}% in 24h — parabolic")
    elif chg < -70: add(-8, f"{chg:.0f}% in 24h — collapsing")
    s = max(0, min(100, round(s)))
    return s, ("SCOUT" if s >= 65 else "WATCH" if s >= 45 else "AVOID"), reasons, liq, vol, traders

def brief(feed):
    data = get(f"https://api.geckoterminal.com/api/v2/networks/solana/{feed}?page=1")["data"]
    rows = []
    for p in data:
        s, v, r, liq, vol, tr = score(p["attributes"])
        rows.append((s, v, p["attributes"]["name"], liq, vol, tr, r, p["attributes"]["address"]))
    rows.sort(reverse=True)
    print(f"Longtail Scout brief — {datetime.now(timezone.utc).isoformat()} · feed={feed} · Solana")
    print("Data: CoinGecko onchain (GeckoTerminal). Heuristics only, not financial advice.\n")
    for s, v, name, liq, vol, tr, r, addr in rows[:10]:
        print(f"{v:5} {s:3}/100  {name}  liq ${liq:,.0f}  vol24h ${vol:,.0f}  traders {tr}")
        for reason in r[:3]: print(f"        {reason}")
        print(f"        https://www.geckoterminal.com/solana/pools/{addr}")
    print(f"\n{len(rows)} pools screened · SCOUT {sum(1 for x in rows if x[1]=='SCOUT')} · "
          f"WATCH {sum(1 for x in rows if x[1]=='WATCH')} · AVOID {sum(1 for x in rows if x[1]=='AVOID')}")
    return {x[7] for x in rows if x[1] == "SCOUT"}

if __name__ == "__main__":
    feed = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "new_pools"
    watch = int(sys.argv[sys.argv.index("--watch") + 1]) if "--watch" in sys.argv else 0
    seen = brief(feed)
    while watch:
        time.sleep(watch)
        fresh = brief(feed) - seen
        if fresh: print("🔔 New SCOUT-grade pools:", ", ".join(fresh))
        seen |= fresh
