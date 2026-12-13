#!/usr/bin/env python3
"""Render README screenshots from live scout data (PIL)."""
import sys
sys.path.insert(0, ".")
from agent import get, score
from PIL import Image, ImageDraw, ImageFont

F = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"
def font(sz, bold=False): return ImageFont.truetype(F % ("-Bold" if bold else ""), sz)
BG, CARD, LINE, TX, MUT, ACC, WARN, BAD = "#0b0f14","#131a22","#22303d","#e8f0f2","#93a7b4","#2ee6a8","#ffb454","#ff6b6b"
VC = {"SCOUT": ACC, "WATCH": WARN, "AVOID": BAD}

def rows(feed):
    out = []
    for p in get(f"https://api.geckoterminal.com/api/v2/networks/solana/{feed}?page=1")["data"]:
        s, v, r, liq, vol, tr = score(p["attributes"])
        out.append((s, v, p, r, liq, vol, tr))
    return sorted(out, key=lambda x: -x[0])

# 1: dashboard
data = rows("trending_pools")[:6]
img = Image.new("RGB", (1280, 800), BG); d = ImageDraw.Draw(img)
d.text((40, 30), "Longtail Scout", font=font(40, True), fill=TX)
d.text((40, 85), "Solana new-pool due-diligence agent · CoinGecko onchain data · explainable scores", font=font(19), fill=MUT)
for i, (s, v, p, r, liq, vol, tr) in enumerate(data):
    x, y = 40 + (i % 3) * 410, 140 + (i // 3) * 310
    d.rounded_rectangle([x, y, x + 390, y + 285], 16, fill=CARD, outline=LINE)
    d.text((x + 20, y + 16), p["attributes"]["name"][:26], font=font(21, True), fill=TX)
    d.rounded_rectangle([x + 285, y + 14, x + 372, y + 44], 14, fill="#0d3b29")
    d.text((x + 300, y + 20), v, font=font(15, True), fill=VC[v])
    d.text((x + 20, y + 52), f"{s}/100", font=font(34, True), fill=TX)
    d.text((x + 20, y + 105), f"Liquidity  ${liq:,.0f}\nVolume 24h ${vol:,.0f}\nTraders    {tr}", font=font(17), fill=MUT)
    yy = y + 185
    for reason in r[:3]:
        d.text((x + 20, yy), reason[:46], font=font(14), fill=MUT); yy += 26
img.save("docs/screenshot-dashboard.png")

# 2: CLI brief
img = Image.new("RGB", (1280, 800), "#0e151d"); d = ImageDraw.Draw(img)
d.text((40, 30), "$ python3 agent.py trending_pools", font=font(22, True), fill=ACC)
y = 90
for s, v, p, r, liq, vol, tr in data[:5]:
    d.text((40, y), f"{v:5} {s:3}/100  {p['attributes']['name']}  liq ${liq:,.0f}  vol24h ${vol:,.0f}  traders {tr}", font=font(19), fill=TX); y += 34
    for reason in r[:2]:
        d.text((70, y), reason[:80], font=font(16), fill=MUT); y += 28
    y += 18
d.text((40, y + 10), "Data: CoinGecko onchain (GeckoTerminal). Heuristics only, not financial advice.", font=font(16), fill=MUT)
img.save("docs/screenshot-cli.png")
print("screenshots done")
