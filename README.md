# Longtail Scout — Solana new-pool due-diligence agent

An autonomous, read-only agent that screens Solana's long tail: it pulls brand-new and
trending Solana DEX pools from CoinGecko onchain data, scores every pool with
transparent, explainable rules, drops obvious risks, and writes a sourced brief.
Every figure links back to the pool data behind it. No trading, no wallet, no keys.

Built 13 Dec 2026 for **Long Tail: AI Agents with CoinGecko Data** (CoinGecko × Superteam),
AI Agents track.

![Dashboard](docs/screenshot-dashboard.png)
![CLI brief](docs/screenshot-cli.png)

## Run it

**Web app** (no build, no dependencies): open `index.html`, or the live demo linked in the
submission. It fetches live data in the browser.

**CLI agent** (Python 3 stdlib only):

```bash
python3 agent.py                 # screen new Solana pools, print ranked brief
python3 agent.py trending_pools  # screen trending pools
python3 agent.py new_pools --watch 300   # monitor mode: re-screen every 5 min, alert on new SCOUT pools
```

## How it works

1. **Fetch** — CoinGecko onchain (GeckoTerminal) `new_pools` / `trending_pools` for
   network `solana`: price, liquidity (`reserve_in_usd`), FDV, 24h volume, buy/sell
   transactions, unique traders, pool age, DEX.
2. **Score (0–100, explainable)** — liquidity depth, volume/liquidity turnover, unique
   traders, buy/sell pressure, FDV-vs-liquidity grounding, pool age, parabolic/collapse
   guards. Every point is listed as a human-readable reason.
3. **Verdict** — `SCOUT` (≥65), `WATCH` (≥45), `AVOID` (<45). Thin-liquidity,
   no-volume, few-trader and parabolic pools are dropped with reasons.
4. **Memo + brief** — click a pool for a due-diligence memo with sources
   (GeckoTerminal pool, Solscan token); generate a copyable agent brief; monitor mode
   auto-refreshes and alerts when a new SCOUT-grade pool appears.

## How CoinGecko API is used

CoinGecko onchain data (GeckoTerminal API, CoinGecko's DEX data product) is the core
data source: `GET /api/v2/networks/solana/new_pools` and `.../trending_pools` drive
screening, scoring, memos and alerts. The public endpoints need no key, so the demo
runs anywhere; an optional CoinGecko API key (see `.env.example`) can be supplied for
higher limits / Analyst endpoints. Data attributed in the UI footer.

## How Solana is used

The agent works entirely on Solana onchain market data: Solana DEX pools (Raydium,
Meteora, Orca, PumpSwap…), Solana token addresses, and Solscan links for verification.
It is read-only by design — research/monitoring agents are explicitly welcome in this
track; it never trades or touches a wallet.

## Honest limits

Scores are heuristics over pool-level aggregates, not a security audit: mint/freeze
authority, holder concentration and honeypot checks are flagged in the memo as manual
verification steps (they need Token Info / holder endpoints). Not financial advice.

## Files

- `index.html` — web app (vanilla JS, zero dependencies)
- `agent.py` — CLI agent (Python stdlib only, same scoring engine)
- `make_screenshots.py` — regenerates README screenshots from live data
- `.env.example` — optional API key placeholder (no real keys)
