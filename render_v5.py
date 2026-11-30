"""Exchange Student Life — weekly guide v3 (photo cover + themed agenda cards).
Usage: python3 render_v3.py week_v3.json out_v3/
Cover photo: set cover.photo (path relative to this folder); section bg: "bg" = photo path or bN placeholder.
"""
import json, sys, html, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).parent.resolve()
e = html.escape
ACCENT = "#FFD84D"   # ESL sun yellow
INK = "#14120F"

CSS = f"""
@font-face{{font-family:'ID';src:url('file:///usr/share/fonts/opentype/inter/InterDisplay-Black.otf');font-weight:900}}
@font-face{{font-family:'ID';src:url('file:///usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf');font-weight:800}}
@font-face{{font-family:'ID';src:url('file:///usr/share/fonts/opentype/inter/InterDisplay-Bold.otf');font-weight:700}}
@font-face{{font-family:'ID';src:url('file:///usr/share/fonts/opentype/inter/InterDisplay-Medium.otf');font-weight:500}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden;font-family:'ID';background:#222}}
.bg{{position:absolute;inset:0;background-size:cover;background-position:center}}
.dim{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.45),rgba(0,0,0,.30) 45%,rgba(0,0,0,.45))}}
.handle{{position:absolute;bottom:46px;left:0;right:0;text-align:center;color:#fff;opacity:.8;font-size:22px;letter-spacing:.12em;font-weight:500}}
/* cover */
.cover{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;color:#fff}}
.date{{font-size:30px;letter-spacing:.1em;font-weight:500;opacity:.9;margin-bottom:34px}}
.l1{{font-weight:900;font-size:120px;letter-spacing:-.055em;line-height:.9}}
.l2{{font-weight:900;font-size:176px;letter-spacing:-.06em;line-height:.86;color:{ACCENT}}}
.sub{{margin-top:34px;font-size:32px;font-weight:500;letter-spacing:.02em;opacity:.92}}
.sticker{{position:absolute;top:120px;right:96px;transform:rotate(8deg);background:{ACCENT};color:{INK};font-weight:800;
         font-size:26px;padding:14px 22px;border-radius:999px;letter-spacing:.02em}}
/* section */
.sec{{position:absolute;inset:60px 54px 110px;display:flex;flex-direction:column;justify-content:center}}
h2{{font-weight:900;font-size:96px;letter-spacing:-.055em;line-height:.9;color:#fff;text-align:center;margin-bottom:34px}}
h2 span{{color:var(--c,{ACCENT})}}
.list{{background:#FBF7F0;border-radius:34px;padding:14px 34px;display:flex;flex-direction:column}}
.row{{display:grid;grid-template-columns:132px 1fr auto;gap:22px;align-items:center;padding:22px 0;border-bottom:2px solid #14120F14}}
.row:last-child{{border-bottom:none}}
.when{{background:{INK};color:#fff;border-radius:18px;padding:12px 0;text-align:center}}
.when b{{display:block;font-size:24px;font-weight:800;letter-spacing:.02em}}
.when i{{display:block;font-style:normal;font-size:21px;font-weight:500;opacity:.8;margin-top:2px}}
.t{{font-size:32px;font-weight:800;letter-spacing:-.02em;color:{INK};line-height:1.08}}
.m{{font-size:22px;font-weight:500;color:#5D564C;margin-top:6px;line-height:1.25}}
.tags{{display:flex;flex-direction:column;gap:8px;align-items:flex-end}}
.tag{{font-size:19px;font-weight:700;padding:6px 14px;border-radius:999px;border:2px solid {INK};color:{INK};white-space:nowrap}}
.tag.free{{background:var(--c,{ACCENT});border-color:var(--c,{ACCENT})}}
.row.mine{{background:repeating-linear-gradient(135deg,#14120F08 0 10px,transparent 10px 20px);border-radius:18px;padding-left:12px;padding-right:12px;margin:6px -12px;border:2px dashed #14120F40}}
.row.mine .when{{background:var(--c,{ACCENT});color:{INK}}}
.kick{{display:block;font-size:34px;font-weight:700;letter-spacing:.02em;opacity:.85;margin-bottom:6px}}
.big .row{{padding:30px 0}} .big .t{{font-size:38px}} .big .m{{font-size:25px}}
/* end */
.end{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;color:#fff;padding:0 90px}}
.end .l1{{font-size:150px}} .end p{{font-size:34px;font-weight:500;margin-top:30px;line-height:1.3;opacity:.92}}
.end .btn{{margin-top:50px;background:{ACCENT};color:{INK};font-weight:800;font-size:32px;padding:22px 40px;border-radius:999px}}
"""

def bg_url(v):
    if not v: v = "b5"
    p = ROOT / (f"bg/{v}.jpg" if not ("/" in v or "." in v) else v)
    return p.as_uri()

def doc(bg, inner, handle):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="bg" style="background-image:url('{bg}')"></div><div class="dim"></div>{inner}
<div class="handle">{e(handle)}</div></body></html>"""

def tag_html(t):
    return f'<span class="tag{" free" if t.lower()=="free" else ""}">{e(t)}</span>'

def main(src, out):
    d = json.loads(pathlib.Path(src).read_text())
    out = pathlib.Path(out).resolve(); out.mkdir(parents=True, exist_ok=True)
    H = d["handle"]; c = d["cover"]
    total_free = sum(1 for s in d["sections"] for i in s["items"] if "free" in [t.lower() for t in i["tags"]])
    total = sum(len(s["items"]) for s in d["sections"])
    slides = [doc(bg_url(c.get("photo")), f"""<div class="sticker">{total} plans · {total_free} free</div>
      <div class="cover"><div class="date">{e(d['week_label'])}</div>
      <div class="l1">{e(c['line1'])}</div><div class="l2">{e(c['line2'])}</div>
      <div class="sub">{e(c['sub'])}</div></div>""", H)]
    for s in d["sections"]:
        rows = "".join(f"""<div class="row{' mine' if i.get('mine') else ''}"><div class="when"><b>{e(i['day'])}</b><i>{e(i['time']) or '&nbsp;'}</i></div>
          <div><div class="t">{e(i['title'])}</div><div class="m">{e(i['where'])}<br>by {e(i['by'])}</div></div>
          <div class="tags">{''.join(tag_html(t) for t in i['tags'])}</div></div>""" for i in s["items"])
        cls = "list big" if len(s["items"]) <= 3 else "list"
        slides.append(doc(bg_url(s.get("bg")), f"""<div class="sec" style="--c:{s['color']}"><h2><span class="kick" style="color:#fff">the</span>{e(s['club'])} <span>club</span></h2>
          <div class="{cls}">{rows}</div></div>""", H))
    slides.append(doc(bg_url(d.get("end_photo","b8")), f"""<div class="end"><div class="l1">save it.<br><span style="color:{ACCENT}">send it.</span></div>
      <p>Send this to the friend you're going with.<br>New plans every Monday.</p>
      <div class="btn">organising something? DM us</div></div>""", H))
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for k, h in enumerate(slides, 1):
            f = out / f"slide_{k:02d}.html"; f.write_text(h)
            pg.goto(f.as_uri()); pg.wait_for_timeout(300)
            pg.screenshot(path=str(out / f"slide_{k:02d}.png"))
        b.close()
    print(f"rendered {len(slides)} slides")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
