"""ESL weekly v8 — simple & readable: 4 clubs, ~6 plans each, one clear row per plan.
Usage: python3 render.py week.json out_dir/
"""
import json, sys, html, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).parent.resolve()
e = html.escape
SUN, INK, PAPER = "#FFD84D", "#0E0D0B", "#F4EFE6"
F = "file:///usr/share/fonts/opentype/inter/InterDisplay-"

CSS = f"""
@font-face{{font-family:'ID';src:url('{F}Black.otf');font-weight:900}}
@font-face{{font-family:'ID';src:url('{F}ExtraBold.otf');font-weight:800}}
@font-face{{font-family:'ID';src:url('{F}Bold.otf');font-weight:700}}
@font-face{{font-family:'ID';src:url('{F}SemiBold.otf');font-weight:600}}
@font-face{{font-family:'ID';src:url('{F}Medium.otf');font-weight:500}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden;font-family:'ID';background:{INK};color:{PAPER}}}
.ph{{position:absolute;inset:-20px;background-size:cover;background-position:center;filter:blur(var(--b,6px)) saturate(1.1);opacity:var(--o)}}
.cvfade{{position:absolute;inset:0;background:linear-gradient(180deg,{INK}55 0%,{INK}10 35%,{INK}CC 75%,{INK} 100%)}}
.top,.foot{{position:absolute;left:72px;right:72px;display:flex;justify-content:space-between;font-size:20px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;opacity:.6}}
.top{{top:52px}} .foot{{bottom:48px}}
.bar{{position:absolute;top:0;left:0;right:0;height:14px;background:var(--c)}}
/* cover */
.cv{{position:absolute;left:72px;right:72px;bottom:130px}}
.cv .k{{font-size:36px;font-weight:700;color:{SUN};margin-bottom:28px}}
.cv h1{{font-weight:900;font-size:172px;line-height:.86;letter-spacing:-.06em}}
.cv h1 em{{font-style:normal;color:{SUN}}}
.chips{{display:flex;gap:14px;margin-top:56px;flex-wrap:wrap}}
.chips span{{font-size:30px;font-weight:800;padding:14px 28px;border-radius:999px;color:{INK}}}
/* club */
.hd{{position:absolute;top:120px;left:72px;right:72px}}
.hd .k{{font-size:30px;font-weight:600;opacity:.65;margin-bottom:8px}}
.hd h2{{font-weight:900;font-size:150px;line-height:.85;letter-spacing:-.06em;color:var(--c)}}
.ls{{position:absolute;top:400px;left:72px;right:72px;bottom:120px;display:flex;flex-direction:column}}
.r{{flex:1;display:grid;grid-template-columns:110px 1fr auto;gap:30px;align-items:center;border-top:2px solid {PAPER}22}}
.r:last-child{{border-bottom:2px solid {PAPER}22}}
.d{{text-align:center;line-height:1}}
.d b{{display:block;font-size:24px;font-weight:800;letter-spacing:.12em;color:var(--c)}}
.d i{{display:block;font-style:normal;font-size:56px;font-weight:900;letter-spacing:-.04em;margin-top:4px}}
.t{{font-size:40px;font-weight:800;letter-spacing:-.02em;line-height:1.08}}
.m{{font-size:25px;font-weight:500;opacity:.7;margin-top:8px}}
.w{{font-size:25px;font-weight:600;margin-top:8px;color:var(--c)}}
.bk{{font-size:21px;font-weight:700;padding:8px 16px;border-radius:999px;border:2px solid {PAPER}55;white-space:nowrap}}
.rt{{display:flex;flex-direction:column;align-items:flex-end;gap:8px;align-self:center}}
.ig{{font-size:19px;font-weight:600;opacity:.6}}
.bk.lib{{background:{SUN};color:{INK};border-color:{SUN};font-weight:900;letter-spacing:.04em}}
.m b{{font-weight:800;opacity:1;color:var(--c)}}
.esl{{font-size:16px;font-weight:800;letter-spacing:.1em;color:{INK};background:{SUN};border-radius:6px;padding:4px 8px;margin-left:12px;vertical-align:7px}}
/* end */
.en{{position:absolute;left:72px;right:72px;top:50%;transform:translateY(-50%)}}
.en h1{{font-weight:900;font-size:190px;line-height:.84;letter-spacing:-.06em}}
.en h1 em{{font-style:normal;color:{SUN}}}
.en p{{font-size:38px;font-weight:500;margin-top:44px;line-height:1.3;opacity:.85}}
"""

def doc(inner, c, ph, o, top, foot, cover=False):
    bg = (ROOT / ph).as_uri() if ph else ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>
<body style="--c:{c}"><div class="ph" style="background-image:url('{bg}');--o:{o}"></div>{'<div class="cvfade"></div>' if cover else ''}<div class="bar"></div>
<div class="top"><span>{top[0]}</span><span>{top[1]}</span></div>{inner}
<div class="foot"><span>{foot[0]}</span><span>{foot[1]}</span></div></body></html>"""

def main(src, out):
    d = json.loads(pathlib.Path(src).read_text())
    out = pathlib.Path(out).resolve(); out.mkdir(parents=True, exist_ok=True)
    H, W, secs = d["handle"], d["week_label"], d["sections"]
    n = len(secs) + 2
    top = ("your week in barcelona", W)
    chips = "".join(f'<span style="background:{s["color"]}">{e(s["club"])}</span>' for s in secs)
    slides = [doc(f"""<div class="cv"><div class="k">{e(W)}</div><h1>your week<br><em>in barcelona</em></h1>
        <div class="chips">{chips}</div></div>""", SUN, d["cover_photo"], "1;--b:0px", ("exchange student life", ""), (H, "swipe →"), True)]
    for k, s in enumerate(secs, 2):
        rows = ""
        for i in s["items"]:
            day, num = i["day"].split(" ") if " " in i["day"] else (i["day"], "")
            pr = f' · <b>{e(i["price"])}</b>' if i.get("price") else ""
            mine = '<span class="esl">ESL</span>' if i.get("mine") else ""
            rows += f"""<div class="r"><div class="d"><b>{e(day)}</b><i>{e(num) or '·'}</i></div>
              <div><div class="t">{e(i['title'])}{mine}</div><div class="w">{e(i['what'])}</div><div class="m">{e(i['time'])} · {e(i['where'])}{pr}</div></div>
              <div class="rt"><div class="bk{' lib' if i['book']=='LINK IN BIO' else ''}">{'' if i['book'] in ('walk in','DM us','LINK IN BIO') else 'book: '}{e(i['book'])}</div></div></div>"""
        slides.append(doc(f"""<div class="hd"><div class="k">{e(s['kicker'])}</div><h2>{e(s['club'])}</h2></div><div class="ls">{rows}</div>""",
                          s["color"], s["photo"], ".16", top, (H, f"{k} / {n}")))
    slides.append(doc(f"""<div class="en"><h1>save it.<br><em>send it.</em></h1>
      <p>Every plan has a "book" tag: find it on Meetup, Luma or Fever.<br>Send this to the friend you're going with.</p></div>""", SUN, d["end_photo"], ".2", top, (H, f"{n} / {n}")))
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for k, h in enumerate(slides, 1):
            f = out / f"slide_{k:02d}.html"; f.write_text(h)
            pg.goto(f.as_uri()); pg.wait_for_timeout(350)
            pg.screenshot(path=str(out / f"slide_{k:02d}.png"))
        b.close()
    print(f"rendered {len(slides)} slides, {sum(len(s['items']) for s in secs)} plans")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
