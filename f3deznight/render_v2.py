"""F3DEZ nightlife carousels, look of 28 Dec 2026 (black, F3DEZ purple, full warm photos, heavy condensed type, no light panels).

python f3deznight/render_v2.py f3deznight/posts/<date>/week.json <out_dir>

cover.style: full photo with a stacked headline ("low" = photo stays bright on top, "full" = photo dimmed all over).
Slides: cover, optional "album" photos, then one per club when there is one day, otherwise one per night, then "last".
Size and photo height adapt to the number of clubs. Examples and tested photo crops: f3deznight/templates/.
Photo crop: {"file","cx","top","h"}: centre x and top/height as a share of the photo.
Keep top+h at 0.87 or less on photos that carry the old watermark.
"""
import base64, html, io, json, pathlib, sys
from PIL import Image, ImageEnhance, ImageOps
from playwright.sync_api import sync_playwright

H = pathlib.Path(__file__).parent
W, HT = 1080, 1350
b64 = lambda b: base64.b64encode(b).decode()
esc = html.escape

def font(name, file, weight="400"):
    return f"@font-face{{font-family:{name};font-weight:{weight};src:url(data:font/woff2;base64,{b64((H/'fonts'/file).read_bytes())})}}"

CSS = font("Anton", "anton-latin-400-normal.woff2") + font("DM", "dm-sans-latin-wght-normal.woff2", "100 1000") + """
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;background:#100b0d;color:#fff;font-family:DM;position:relative;overflow:hidden}
.a{position:absolute}
.t{font-family:Anton;text-transform:uppercase;line-height:1.06;letter-spacing:-.005em;font-weight:400}
.it{transform:skewX(-9deg);display:inline-block;transform-origin:0 100%}
.ph{position:absolute;overflow:hidden;background:#000}
.ph img{position:absolute;inset:0;width:100%;height:100%}
.ph i{position:absolute;inset:0;mix-blend-mode:color;background:#8d63e6}
.row{display:flex;justify-content:space-between;align-items:center;border-top:2px solid #3a2f38}
.row:first-child{border-top:0}
"""
P, INK, SIL, PAP = "#b07be6", "#1b1416", "#cfc6bf", "#f7f3ee"
LOGO = "data:image/png;base64," + b64((H / "logo_guestlist.png").read_bytes())

def logo(x, y, w):
    return f'<img class="a" src="{LOGO}" style="left:{x}px;top:{y}px;width:{w}px">'

def photo(p, x, y, w, h, tint=0, extra=""):
    im = ImageOps.exif_transpose(Image.open(H / "photos" / p["file"])).convert("RGB")
    im = ImageEnhance.Brightness(im).enhance(p.get("light", 1.08))
    r_, g_, b_ = im.split()  # slightly warmer, natural skin
    im = Image.merge("RGB", (r_.point(lambda v: min(255, int(v * 1.03))), g_, b_.point(lambda v: int(v * .93))))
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

def shade(stops):
    g = ",".join(f"rgba(16,11,13,{a}) {y}%" for a, y in stops)
    return f'<b style="position:absolute;inset:0;background:linear-gradient(180deg,{g})"></b>'

def cover(w):
    c = w["cover"]
    sh = {"low": [(.45, 0), (.05, 22), (.2, 42), (.9, 72), (1, 100)], "full": [(.62, 0), (.62, 70), (.95, 100)]}[c["style"]]
    out = photo(c["photo"], 0, 0, W, HT, 0, shade(sh))
    for ln in c["lines"]:
        k = ln["kind"]
        st = f'font-size:{ln["size"]}px;left:{ln["x"]}px;top:{ln["y"]}px;white-space:nowrap;'
        st += {"white": f"color:{PAP}", "purple": f"color:{P}", "outline": f"color:transparent;-webkit-text-stroke:5px {P}"}[k]
        t = esc(ln["text"])
        out += f'<div class="a t" style="{st}">' + (f'<span class="it">{t}</span>' if ln.get("italic") else t) + "</div>"
    lx, ly = c["logo"]
    return out + f'<p class="a" style="left:68px;bottom:76px;width:{c.get("sub_w",560)}px;font-size:36px;line-height:1.35;font-weight:500;color:{PAP}">{esc(c["sub"])}</p>' + logo(lx, ly, 370)

def club(v, i):
    """Full photo, club name and price over the dark lower part."""
    pre = '<span style="font-family:DM;font-size:34px;font-weight:600;text-transform:none;letter-spacing:0">from </span>' if v["entry"].upper().startswith("FROM") else ""
    price = v["entry"].split()[-1]
    facts = "".join(f'<div style="flex:1"><p style="font-size:32px;color:{SIL}">{esc(k)}</p><p style="font-size:35px;font-weight:600;margin-top:4px">{esc(t)}</p></div>' for k, t in v["facts"])
    return (photo(v["crop"], 0, 0, W, HT, 0, shade([(.4, 0), (0, 18), (0, 45), (.88, 68), (1, 82), (1, 100)])) + logo(60, 56, 250)
            + f'<div class="a" style="left:64px;right:64px;bottom:72px;color:{PAP}">'
            f'<div style="display:flex;justify-content:space-between;align-items:flex-end"><div class="t" style="font-size:{190 if len(v["name"]) < 8 else 144}px">{esc(v["name"])}</div>'
            f'<div class="t" style="font-size:190px;color:{P};white-space:nowrap">{pre}{esc(price)}</div></div>'
            f'<p style="font-size:38px;margin:18px 0 30px;font-weight:500">{esc(v["line"])}</p>'
            f'<div style="display:flex;border-top:2px solid #4a3d48;padding-top:26px">{facts}</div></div>')

def short(v):
    t = v["until"].replace("till", "until")
    for a, b in ((" with our flyer", ""), (" with the F3DEZ list", ""), ("get in before", "before"), ("drinks not included", "no drink")):
        t = t.replace(a, b)
    return t

def album(a):
    """A real photo on its own, no text."""
    return photo(a["crop"], 0, 0, W, HT, 0, shade([(.4, 0), (0, 18), (0, 100)])) + logo(60, 56, 250)

def night(d, i):
    """Photo on top, the day over its lower edge, clubs and prices on black."""
    vs = d["venues"]
    ph = d.get("photo_h", {1: 860, 2: 800, 3: 760, 4: 690}.get(len(vs), 620))
    r = ""
    for v in vs:
        pr = esc(v["entry"]).replace("FROM ", '<span style="font-family:DM;font-size:28px;font-weight:600;text-transform:none">from </span>')
        r += (f'<div class="row" style="flex:1"><div style="display:flex;align-items:center;gap:20px"><span class="t" style="font-size:72px">{esc(v["name"])}</span>'
              f'<span style="font-size:31px;font-weight:600;color:{SIL};margin-top:14px">{esc(v["age"])}</span></div>'
              f'<div style="text-align:right"><div class="t" style="font-size:62px;line-height:1.1;color:{P}">{pr}</div><p style="font-size:31px;line-height:1.1;color:{SIL};font-weight:500">{esc(short(v))}</p></div></div>')
    col = P if d.get("accent") else PAP
    size = d.get("size", {8: 184, 9: 152}.get(len(d["day"]), 200))
    return (photo(d["crop"], 0, 0, W, ph, 0, shade([(.4, 0), (0, 22), (0, 48), (.7, 80), (1, 97), (1, 100)])) + logo(60, 52, 250)
            + f'<div class="a t" style="left:60px;top:{ph-int(size*1.02)}px;font-size:{size}px;color:{col};white-space:nowrap">{esc(d["day"])}</div>'
            f'<div class="a" style="right:64px;top:{ph-84}px;font-size:36px;font-weight:600;color:{PAP}">{esc(d["date"])}</div>'
            f'<div class="a" style="left:64px;right:64px;top:{ph+22}px;bottom:104px;display:flex;flex-direction:column;color:{PAP}">{r}</div>'
            f'<p class="a" style="left:64px;right:64px;bottom:46px;font-size:34px;font-weight:500;color:{PAP}">{esc(d["note"])}</p>')

def last(l):
    steps = "".join(f'<div style="display:flex;gap:34px;align-items:baseline;margin-top:26px"><span class="t" style="font-size:84px;color:{P};width:60px">{n}</span>'
                    f'<p style="font-size:40px;line-height:1.3;font-weight:500">{esc(s)}</p></div>' for n, s in enumerate(l["steps"], 1))
    a, b = l["title"]
    return (logo(190, 96, 700)
            + f'<div class="a" style="left:72px;right:72px;top:492px"><div class="t" style="font-size:{l.get("size",128)}px;color:{PAP}">{esc(a)} <span style="color:{P}">{esc(b)}</span></div>{steps}</div>'
            f'<p class="a" style="left:72px;right:72px;bottom:70px;font-size:34px;line-height:1.38;color:{SIL}">{esc(l["note"])}</p>')

def halo(inner):
    """The slide as a rounded card on a soft purple halo (Lorenzo's pick, 28 Dec)."""
    bg = ("radial-gradient(620px 560px at 100% 4%,#7a3fc4 0,rgba(122,63,196,0) 100%),radial-gradient(560px 760px at 0 46%,#5b2f9c 0,rgba(91,47,156,0) 100%),"
          "radial-gradient(760px 520px at 78% 100%,#6d38b0 0,rgba(109,56,176,0) 100%),#150d1c")
    return (f'<div class="a" style="inset:0;background:{bg}"></div>'
            f'<div class="a" style="left:0;top:0;width:1080px;height:1350px;transform:translate(54px,67.5px) scale(.9);transform-origin:0 0;border-radius:44px;overflow:hidden;background:#100b0d">{inner}</div>')

def slides(w):
    s = [cover(w)] + [album(a) for a in w.get("album", [])]
    if len(w["days"]) == 1:
        s += [club(v, i) for i, v in enumerate(w["days"][0]["venues"])]
    else:
        s += [night(d, i) for i, d in enumerate(w["days"])]
    return s[:1] + [halo(x) for x in s[1:] + [last(w["last"])]]

def main(src, out, only=None):
    """only="cover": just slide_01 (build.py puts it in front of the pass slides)."""
    w = json.loads(pathlib.Path(src).read_text())
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        try:
            b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        except Exception:
            b = p.chromium.launch(args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": W, "height": HT})
        for i, s in enumerate([cover(w)] if only == "cover" else slides(w), 1):
            pg.set_content(f"<style>{CSS}</style><body>{s}</body>")
            pg.evaluate("document.fonts.ready")
            over = pg.evaluate("""()=>[...document.querySelectorAll('.t,p,span')].filter(e=>{const r=e.getBoundingClientRect();return r.right>1080||r.bottom>1350||r.left<0}).map(e=>e.textContent)""")
            if over: print("OVERFLOW", i, over)
            pg.screenshot(path=str(out / f"slide_{i:02d}.png"))
        b.close()

if __name__ == "__main__":
    main(*sys.argv[1:4])
