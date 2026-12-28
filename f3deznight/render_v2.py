"""F3DEZ nightlife carousels, look of 28 Dec 2026 (black, F3DEZ purple, light panels, heavy condensed type).

python f3deznight/render_v2.py f3deznight/posts/<date>/week.json <out_dir>

cover.style: "photo" (full photo, headline at the bottom) or "type" (black, stacked headline).
Slides: one per club when there is one day, otherwise one per night.
Photo crop: {"file","cx","top","h"}: centre x and top/height as a share of the photo.
Keep top+h at 0.87 or less on photos that carry the old watermark.
"""
import base64, html, io, json, pathlib, sys
from PIL import Image, ImageOps
from playwright.sync_api import sync_playwright

H = pathlib.Path(__file__).parent
W, HT = 1080, 1350
b64 = lambda b: base64.b64encode(b).decode()
esc = html.escape

def font(name, file, weight="400"):
    return f"@font-face{{font-family:{name};font-weight:{weight};src:url(data:font/woff2;base64,{b64((H/'fonts'/file).read_bytes())})}}"

CSS = font("Anton", "anton-latin-400-normal.woff2") + font("DM", "dm-sans-latin-wght-normal.woff2", "100 1000") + """
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;background:#0b0a0d;color:#fff;font-family:DM;position:relative;overflow:hidden}
.a{position:absolute}
.t{font-family:Anton;text-transform:uppercase;line-height:1.06;letter-spacing:-.005em;font-weight:400}
.it{transform:skewX(-9deg);display:inline-block;transform-origin:0 100%}
.ph{position:absolute;overflow:hidden;background:#000}
.ph img{position:absolute;inset:0;width:100%;height:100%}
.ph i{position:absolute;inset:0;mix-blend-mode:color;background:#8d63e6}
.row{display:flex;justify-content:space-between;align-items:center;border-top:2px solid #17141d}
.row:first-child{border-top:0}
"""
P, INK, SIL, PAP = "#9b7be0", "#17141d", "#c9c7cf", "#f3f1f8"
LOGO = "data:image/png;base64," + b64((H / "logo_guestlist.png").read_bytes())

def logo(x, y, w):
    return f'<img class="a" src="{LOGO}" style="left:{x}px;top:{y}px;width:{w}px">'

def tab(x, y, w=330, h=176):
    """Logo on a light block, so the word GUESTLIST stays readable on dark slides."""
    return f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{PAP}"></div>' + logo(x + 40, y + (h - (w - 80) * .36) / 2, w - 80)

def photo(p, x, y, w, h, tint=.55, extra=""):
    im = ImageOps.exif_transpose(Image.open(H / "photos" / p["file"])).convert("RGB")
    iw, ih = im.size
    ch = p.get("h", .87) * ih
    cw = ch * w / h
    if cw > iw:
        cw, ch = iw, iw * h / w
    x0 = min(max(p.get("cx", .5) * iw - cw / 2, 0), iw - cw)
    y0 = min(p.get("top", 0) * ih, ih - ch)
    im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=93)
    return (f'<div class="ph" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">'
            f'<img src="data:image/jpeg;base64,{b64(b.getvalue())}"><i style="opacity:{tint}"></i>{extra}</div>')

def cover(w):
    c = w["cover"]
    if c["style"] == "photo":
        shade = '<b style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(11,10,13,.5) 0,rgba(11,10,13,.12) 28%,rgba(11,10,13,.25) 50%,rgba(11,10,13,.93) 84%)"></b>'
        l1, l2 = c["title"]
        return (photo(c["photo"], 0, 0, W, HT, c.get("tint", .6), shade) + tab(0, 0)
                + f'<div class="a" style="left:64px;right:64px;bottom:88px"><div class="t" style="font-size:{c.get("size",196)}px">{esc(l1)}<br><span style="color:{P}">{esc(l2)}</span></div>'
                f'<p style="font-size:38px;line-height:1.35;margin-top:30px;color:#fff;font-weight:500">{esc(c["sub"])}</p></div>')
    out = ""
    for ln in c["lines"]:
        st = f'font-size:{ln["size"]}px;left:{ln["x"]}px;top:{ln["y"]}px;white-space:nowrap;'
        k = ln["kind"]
        st += {"silver": f"color:{SIL}", "purple": f"color:{P}", "outline": f"color:transparent;-webkit-text-stroke:5px {P}"}[k]
        t = esc(ln["text"])
        out += f'<div class="a t" style="{st}">' + (f'<span class="it">{t}</span>' if ln.get("italic") else t) + "</div>"
    return out + (f'<p class="a" style="left:72px;bottom:84px;width:560px;font-size:36px;line-height:1.35;color:{SIL}">{esc(c["sub"])}</p>') + tab(W - 330, HT - 176)

def club(v, i):
    """Photo on one half, price block and light panel on the other."""
    left = i % 2 == 0
    px, tx = (0, 540) if left else (540, 0)
    facts = "".join(f'<p style="font-size:33px;line-height:1.5"><b>{esc(k)}:</b> {esc(t)}</p>' for k, t in v["facts"])
    pre = "from" if v["entry"].upper().startswith("FROM") else ""
    price = v["entry"].split()[-1]
    return (photo(v["crop"], px, 0, 540, HT)
            + f'<div class="a" style="left:{tx}px;top:0;width:540px;height:520px;background:{P};color:{INK}">'
            f'<span class="a" style="left:48px;top:48px;font-size:36px;font-weight:600">{pre}</span>'
            f'<span class="a t" style="left:44px;bottom:18px;font-size:290px;line-height:1.2">{esc(price)}</span></div>'
            f'<div class="a" style="left:{tx}px;top:520px;width:540px;height:830px;background:{PAP};color:{INK};padding:48px 44px 0 48px">'
            f'<div class="t" style="font-size:{132 if len(v["name"]) < 8 else 104}px">{esc(v["name"])}</div>'
            f'<p style="font-size:36px;line-height:1.35;margin:26px 0 34px">{esc(v["line"])}</p>{facts}</div>'
            + logo(tx + 48, 1216, 210))

def rows(vs, name=62, small=30, pad=0):
    r = ""
    for v in vs:
        free = v["entry"] == "FREE"
        pr = esc(v["entry"]).replace("FROM ", '<span style="font-size:.5em;font-family:DM;font-weight:600;text-transform:none">from </span>')
        tag = f'<span class="t" style="font-size:{name}px;white-space:nowrap;' + (f'background:{P};padding:0 16px' if free else '') + f'">{pr}</span>'
        r += (f'<div class="row" style="flex:1"><div><div class="t" style="font-size:{name}px">{esc(v["name"])}</div>'
              f'<p style="font-size:{small}px;line-height:1.25;margin-top:4px;font-weight:500">{esc(v["short"])}</p></div>{tag}</div>')
    return r

def night(d, i):
    vs, day, num = d["venues"], d["day"], d["date"]
    if d.get("shape", "split") == "top":  # wide photo above, day block and list below
        ph = d.get("photo_h", 560)
        return (photo(d["crop"], 0, 0, W, ph)
                + f'<div class="a" style="left:0;top:{ph}px;width:400px;bottom:0;background:{P};color:{INK}">'
                f'<div class="a t" style="left:44px;top:36px;font-size:{d.get("size",96)}px">{esc(day)}</div>'
                f'<div class="a" style="left:46px;top:{36+int(d.get("size",96)*1.2)}px;font-size:36px;font-weight:600">{esc(num)}</div>'
                f'<p class="a" style="left:46px;right:36px;bottom:44px;font-size:30px;line-height:1.32;font-weight:500">{esc(d["note"])}</p></div>'
                f'<div class="a" style="left:400px;right:0;top:{ph}px;bottom:0;background:{PAP};color:{INK};padding:16px 48px 16px 44px;display:flex;flex-direction:column">{rows(vs)}</div>')
    left = d.get("photo_side", "left") == "left"
    pw = d.get("photo_w", 440)
    px, tx = (0, pw) if left else (W - pw, 0)
    dark = d.get("block") == "black"
    bg, fg = (("#0b0a0d", P) if dark else (P, INK))
    return (photo(d["crop"], px, 0, pw, HT)
            + f'<div class="a" style="left:{tx}px;top:0;width:{W-pw}px;height:430px;background:{bg};color:{fg}">'
            f'<div class="a t" style="left:46px;top:34px;font-size:{d.get("size",150)}px">{esc(day)}</div>'
            f'<div class="a" style="left:50px;top:{34+int(d.get("size",150)*1.12)}px;font-size:36px;font-weight:600">{esc(num)}</div>'
            f'<p class="a" style="left:50px;right:44px;bottom:36px;font-size:30px;line-height:1.32;font-weight:500;color:{"#fff" if dark else INK}">{esc(d["note"])}</p></div>'
            f'<div class="a" style="left:{tx}px;top:430px;width:{W-pw}px;bottom:0;background:{PAP};color:{INK};padding:14px 48px 14px 50px;display:flex;flex-direction:column">{rows(vs, 70, 31)}</div>')

def last(l):
    steps = "".join(f'<div style="display:flex;gap:34px;align-items:baseline;margin-top:26px"><span class="t" style="font-size:84px;color:{P};width:60px">{n}</span>'
                    f'<p style="font-size:40px;line-height:1.3;font-weight:500">{esc(s)}</p></div>' for n, s in enumerate(l["steps"], 1))
    a, b = l["title"]
    return (f'<div class="a" style="left:0;top:0;width:1080px;height:440px;background:{PAP}"></div>' + logo(230, 98, 620)
            + f'<div class="a" style="left:72px;right:72px;top:492px"><div class="t" style="font-size:{l.get("size",128)}px;color:{SIL}">{esc(a)} <span style="color:{P}">{esc(b)}</span></div>{steps}</div>'
            f'<p class="a" style="left:72px;right:72px;bottom:70px;font-size:31px;line-height:1.38;color:{SIL}">{esc(l["note"])}</p>')

def slides(w):
    s = [cover(w)]
    if len(w["days"]) == 1:
        s += [club(v, i) for i, v in enumerate(w["days"][0]["venues"])]
    else:
        s += [night(d, i) for i, d in enumerate(w["days"])]
    return s + [last(w["last"])]

def main(src, out):
    w = json.loads(pathlib.Path(src).read_text())
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        try:
            b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        except Exception:
            b = p.chromium.launch(args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": W, "height": HT})
        for i, s in enumerate(slides(w), 1):
            pg.set_content(f"<style>{CSS}</style><body>{s}</body>")
            pg.evaluate("document.fonts.ready")
            over = pg.evaluate("""()=>[...document.querySelectorAll('.t,p,span')].filter(e=>{const r=e.getBoundingClientRect();return r.right>1080||r.bottom>1350||r.left<0}).map(e=>e.textContent)""")
            if over: print("OVERFLOW", i, over)
            pg.screenshot(path=str(out / f"slide_{i:02d}.png"))
        b.close()

if __name__ == "__main__":
    main(*sys.argv[1:3])
