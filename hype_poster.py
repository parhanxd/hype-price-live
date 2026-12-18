#!/usr/bin/env python3
"""Hyperliquid (HYPE) modern price card, CoinMarketCap realtime data.

Standalone: runs on the owner's own GitHub Actions / server.
Env: BOT_TOKEN, CHAT_ID, HANDLE. Use --send to post to Telegram.
"""
import argparse, json, os, random, urllib.request, uuid
from datetime import datetime, timezone, timedelta
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
LOGO = ROOT / "assets" / "hype-cmc-logo.png"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
CMC_ID = 32196

def font(size, bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT, size)

def centered(d, xy, text, fnt, fill):
    box = d.textbbox((0, 0), text, font=fnt)
    d.text((xy[0]-(box[2]-box[0])/2, xy[1]-(box[3]-box[1])/2-box[1]), text, font=fnt, fill=fill)

def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

def fetch_cmc():
    data = get_json("https://api.coinmarketcap.com/data-api/v3/cryptocurrency/listing"
                    "?start=1&limit=15&sortBy=market_cap&sortType=desc&convert=USD,IDR")
    for c in data["data"]["cryptoCurrencyList"]:
        if c["id"] == CMC_ID:
            return c, {q["name"]: q for q in c["quotes"]}
    raise RuntimeError("HYPE tidak ditemukan di CoinMarketCap")

def fetch_chart():
    data = get_json(f"https://api.coinmarketcap.com/data-api/v3/cryptocurrency/detail/chart?id={CMC_ID}&range=1D")
    points = sorted((int(ts), v["v"][0]) for ts, v in data["data"]["points"].items())
    return points

def pct_change_5m(points, price):
    if not points:
        return 0.0
    target = points[-1][0] - 300
    _, old = min(points, key=lambda x: abs(x[0] - target))
    return (price / old - 1) * 100 if old else 0.0

def make_card(quotes, handle):
    usd, idr = quotes["USD"], quotes["IDR"]
    price, pct24, pct1 = usd["price"], usd["percentChange24h"], usd["percentChange1h"]
    chart = fetch_chart()
    pts = [p for _, p in chart][-96:]
    pct5 = pct_change_5m(chart, price)
    W, H = 1280, 720
    img = Image.new("RGB", (W, H), (4, 18, 16))
    px = img.load()
    for y in range(H):
        for x in range(0, W, 4):
            t = x/W*0.6 + y/H*0.4
            col = (int(4+10*t), int(18+34*t), int(16+28*t))
            for dx in range(4):
                px[x+dx, y] = col
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-260, -320, 520, 360), fill=(151, 252, 228, 70))
    gd.ellipse((820, 300, 1500, 900), fill=(20, 220, 180, 55))
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    img.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(3)
    for _ in range(160):
        x, y, r = rng.randrange(W), rng.randrange(H), rng.choice([1, 2, 3])
        d.ellipse((x-r, y-r, x+r, y+r), fill=(255, 255, 255, 55))
    d.rounded_rectangle((56, 48, W-56, H-48), radius=42, fill=(255, 255, 255, 18),
                        outline=(151, 252, 228, 90), width=2)
    try:
        if not LOGO.exists():
            LOGO.parent.mkdir(parents=True, exist_ok=True)
            req = urllib.request.Request(
                f"https://s2.coinmarketcap.com/static/img/coins/200x200/{CMC_ID}.png",
                headers={"User-Agent": "Mozilla/5.0"})
            LOGO.write_bytes(urllib.request.urlopen(req, timeout=20).read())
        logo = Image.open(LOGO).convert("RGBA").resize((92, 92), Image.LANCZOS)
        img.paste(logo, (96, 82), logo)
    except Exception:
        pass
    d.text((212, 88), "Hyperliquid", font=font(54), fill=(245, 255, 252))
    d.text((214, 148), "HYPE / USD  •  Perpetual DEX", font=font(30, False), fill=(151, 252, 228))
    d.rounded_rectangle((1010, 88, 1184, 142), radius=27, fill=(151, 252, 228))
    centered(d, (1097, 115), "● LIVE", font(30), (7, 42, 36))
    centered(d, (640, 360), f"${price:,.2f}", font(218), (255, 255, 255))
    def chip(cx, label, value):
        d.rounded_rectangle((cx-150, 510, cx+150, 580), radius=35,
                            fill=(255, 255, 255, 24), outline=(151, 252, 228, 70), width=1)
        centered(d, (cx, 545), f"{label}  {(0.0 if abs(value) < 0.005 else value):+.2f}%", font(29), (235, 255, 250))
    chip(300, "5 MIN", pct5)
    chip(640, "1 HOUR", pct1)
    chip(980, "24 HOURS", pct24)
    x0, x1, y0, y1 = 110, 1170, 588, 648
    lo, hi = min(pts), max(pts)
    coords = [(x0+i*(x1-x0)/(len(pts)-1), y1-(p-lo)/((hi-lo) or 1)*(y1-y0)) for i, p in enumerate(pts)]
    d.line(coords, fill=(151, 252, 228), width=5, joint="curve")
    lx, ly = coords[-1]
    d.ellipse((lx-9, ly-9, lx+9, ly+9), fill=(255, 255, 255), outline=(151, 252, 228), width=4)
    wib = datetime.now(timezone.utc)
    d.text((96, 662), handle, font=font(28), fill=(205, 245, 235))
    txt = f"CoinMarketCap • {wib:%d %b %Y %H:%M} UTC"
    d.text((W-96-d.textlength(txt, font=font(28, False)), 662), txt,
           font=font(28, False), fill=(205, 245, 235))
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"hype-{datetime.now(timezone.utc):%Y%m%d-%H%M%S}.png"
    img.save(path, optimize=True)
    return path, pct5

def send_photo(chat_id, photo, caption):
    token = os.environ.get("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("BOT_TOKEN belum diisi")
    boundary = uuid.uuid4().hex
    body = b""
    for name, value in (("chat_id", str(chat_id)), ("caption", caption)):
        body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n".encode()
    body += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"photo\"; "
             f"filename=\"{Path(photo).name}\"\r\nContent-Type: image/png\r\n\r\n").encode()
    body += Path(photo).read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendPhoto", data=body,
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--handle", default=os.environ.get("HANDLE", "@HYPEPriceLive"))
    ap.add_argument("--chat-id", default=os.environ.get("CHAT_ID"))
    ap.add_argument("--send", action="store_true")
    args = ap.parse_args()
    coin_data, quotes = fetch_cmc()
    card, pct5 = make_card(quotes, args.handle)
    result = {"price_usd": quotes["USD"]["price"], "price_idr": quotes["IDR"]["price"],
              "pct_5m": pct5, "pct_1h": quotes["USD"]["percentChange1h"],
              "pct_24h": quotes["USD"]["percentChange24h"], "card": str(card), "sent": False}
    if args.send:
        if not args.chat_id:
            ap.error("--send needs --chat-id / CHAT_ID")
        arrow = "🟢" if quotes["USD"]["percentChange24h"] >= 0 else "🔴"
        resp = send_photo(args.chat_id, card,
                          f"{arrow} HYPE ${quotes['USD']['price']:,.2f} "
                          f"({pct5:+.2f}% in 5 min, {quotes['USD']['percentChange24h']:+.2f}% in 24 hours) {args.handle}")
        result["sent"] = bool(resp.get("ok"))
        result["message_id"] = resp.get("result", {}).get("message_id")
        result["chat_id"] = resp.get("result", {}).get("chat", {}).get("id")
        result["chat_username"] = resp.get("result", {}).get("chat", {}).get("username")
        if not resp.get("ok"):
            raise RuntimeError(f"Telegram menolak kiriman: {resp.get('description')}")
    print(json.dumps(result))

if __name__ == "__main__":
    main()
