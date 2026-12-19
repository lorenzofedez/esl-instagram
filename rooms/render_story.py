"""Render a 1080x1920 Instagram Story for one verified room, plus a 1080x1350 feed post image.
Usage: python rooms/render_story.py rooms/<id>/room.json   -> rooms/<id>/story.jpg (+ post.jpg with --post)
room.json fields: city, area, type, rent, bills ("included"|"fixed"|"variable"), bills_amount,
available_from (YYYY-MM-DD), min_stay, photo (local path or URL), handle (Instagram account of the city)."""
import json, sys, html, pathlib, datetime
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent.resolve()
F = (HERE / "fonts").as_uri()
Y, INK = "#FFD84D", "#14120F"
e = html.escape
TYPES = {"room": "Private room", "apartment": "Entire apartment", "residence": "Student residence"}

def fmt_date(s):
    try: return datetime.date.fromisoformat(s).strftime("%-d %b")
    except Exception: return s or "now"

# Story (1080x1920) and feed post (1080x1350, 4:5) share one layout, with different sizes.
SIZES = {"story": dict(h=1920, ph=1080, ok=150, box=1130, area=104, price=92, gap=34, cta=170, hb=90),
         "post": dict(h=1350, ph=720, ok=50, box=760, area=88, price=76, gap=20, cta=110, hb=45)}

def build(r, photo_uri, kind="story"):
    z = SIZES[kind]
    bills = {"included": "bills included", "fixed": f"+ €{r.get('bills_amount')} bills", "variable": "+ bills"}.get(r.get("bills"), "")
    facts = [TYPES.get(r.get("type"), r.get("type", "")), f"from {fmt_date(r.get('available_from'))}"]
    if r.get("min_stay") and "no" not in r["min_stay"].lower(): facts.append(f"min {r['min_stay']}")
    return f"""<html><head><style>
@font-face{{font-family:I;src:url('{F}/inter-latin-500-normal.woff2');font-weight:500}}
@font-face{{font-family:I;src:url('{F}/inter-latin-800-normal.woff2');font-weight:800}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:{z['h']}px;background:{Y};font-family:I;color:{INK};position:relative;overflow:hidden}}
.ph{{position:absolute;top:0;left:0;width:1080px;height:{z['ph']}px;background:url('{photo_uri}') center/cover}}
.ok{{position:absolute;top:{z['ok']}px;left:60px;background:#fff;border-radius:999px;padding:18px 30px;font-weight:800;font-size:32px}}
.box{{position:absolute;top:{z['box']}px;left:70px;right:70px}}
.city{{font-weight:800;font-size:40px;letter-spacing:.04em;text-transform:uppercase}}
.area{{font-weight:800;font-size:{z['area']}px;line-height:.95;letter-spacing:-.03em;margin-top:8px}}
.price{{font-weight:800;font-size:{z['price']}px;margin-top:{z['gap']}px}} .price small{{font-size:40px;font-weight:500}}
.facts{{font-weight:500;font-size:40px;margin-top:18px;line-height:1.35}}
.cta{{position:absolute;bottom:{z['cta']}px;left:70px;right:70px;background:{INK};color:#fff;border-radius:999px;
      text-align:center;font-weight:800;font-size:38px;padding:30px 20px}}
.h{{position:absolute;bottom:{z['hb']}px;left:0;right:0;text-align:center;font-weight:500;font-size:30px}}
</style></head><body>
<div class="ph"></div><div class="ok">✅ Verified by Exchange Student Life</div>
<div class="box"><div class="city">Room for rent · {e(r.get('city',''))}</div>
<div class="area">{e(r.get('area',''))}</div>
<div class="price">€{e(str(r.get('rent','')))}<small> /month · {e(bills)}</small></div>
<div class="facts">{e(' · '.join(facts))}</div></div>
<div class="cta">Want it? Link in bio → "I'm looking for a place"</div>
<div class="h">@{e(r.get('handle',''))}</div></body></html>"""

def main():
    p = pathlib.Path(sys.argv[1]); r = json.loads(p.read_text())
    photo = r["photo"]; uri = photo if photo.startswith("http") else (p.parent / photo).resolve().as_uri()
    kinds = ["story"] + (["post"] if "--post" in sys.argv else [])
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for kind in kinds:
            out = p.parent / f"{kind}.jpg"; h = SIZES[kind]["h"]
            pg = b.new_page(viewport={"width": 1080, "height": h})
            tmp = p.parent / f"_{kind}.html"; tmp.write_text(build(r, uri, kind), encoding="utf-8")
            pg.goto(tmp.resolve().as_uri()); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(400)
            pg.screenshot(path=str(out), type="jpeg", quality=90); pg.close(); tmp.unlink()
            print(out)
        b.close()

if __name__ == "__main__":
    main()
