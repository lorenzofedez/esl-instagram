"""F3DEZ Sport & Social weekly carousel (style of the 24-29 Nov post).
Usage: python3 render_f3dez.py week.json out_dir/
Slides: 1 cover "THIS WEEK" · 2 F3DEZ weekly schedule · 3 more sport in Barcelona (optional) · end
"""
import json, sys, html, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).parent.resolve()
e = html.escape
F = (ROOT / "fonts").as_uri()
LOGO = (ROOT / "logo.png").as_uri()
CREAM, LILAC, PURPLE, BG = "#F2EDE4", "#D99BF5", "#7C4DFF", "#0A0910"

CSS = f"""
@font-face{{font-family:Anton;src:url('{F}/anton.woff2')}}
@font-face{{font-family:Bar;src:url('{F}/barlow-600.woff2');font-weight:600}}
@font-face{{font-family:Bar;src:url('{F}/barlow-700.woff2');font-weight:700}}
@font-face{{font-family:Bar;src:url('{F}/barlow-800.woff2');font-weight:800}}
@font-face{{font-family:Ser;src:url('{F}/serif-italic.woff2');font-style:italic}}
@font-face{{font-family:Int;src:url('{F}/inter-600.woff2');font-weight:600}}
@font-face{{font-family:Int;src:url('{F}/inter-800.woff2');font-weight:800}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden;background:{BG};color:{CREAM};font-family:Bar}}
.logo{{position:absolute;mix-blend-mode:screen}}
.sp{{font-family:Int;font-weight:800;letter-spacing:.22em;text-transform:uppercase}}
/* cover */
.ph{{position:absolute;inset:0;background-size:cover;background-position:center;filter:grayscale(1) contrast(1.08) brightness(.82)}}
.fade{{position:absolute;inset:0;background:linear-gradient(180deg,{BG}88 0%,{BG}00 22%,{BG}00 40%,{BG}DD 66%,{BG} 82%)}}
.wk{{position:absolute;top:70px;right:64px;font-size:19px;opacity:.85}}
.cv{{position:absolute;left:64px;right:64px;bottom:64px}}
.cv .dt{{font-family:Ser;font-style:italic;font-size:70px;line-height:1;margin-bottom:6px}}
.cv h1{{font-family:Anton;font-weight:400;font-size:236px;line-height:.92;letter-spacing:-.01em;white-space:nowrap}}
.cv h1 em{{font-style:normal;color:{LILAC}}}
.stats{{display:flex;border-top:2px solid {CREAM}33;margin-top:34px;padding-top:26px}}
.st{{flex:1;padding-left:26px;border-left:2px solid {CREAM}33}} .st:first-child{{padding-left:0;border-left:0}}
.st b{{display:block;font-family:Anton;font-weight:400;font-size:84px;line-height:1}}
.st span{{display:block;font-size:15px;margin-top:10px;opacity:.8}}
.st.l b{{color:{LILAC}}}
.btm{{display:flex;justify-content:space-between;align-items:center;margin-top:44px}}
.btm .tags{{font-size:16px;opacity:.85}}
.pill{{background:{PURPLE};color:#fff;font-size:17px;padding:16px 26px;border-radius:999px}}
/* schedule */
.glow{{position:absolute;inset:0;background:radial-gradient(900px 600px at 50% -10%,#3a1f6b55,transparent 70%)}}
.hd{{position:absolute;top:56px;left:0;right:0;text-align:center}}
.hd h2{{font-family:Anton;font-weight:400;font-size:116px;line-height:.95;margin-top:6px}}
.hd .rng{{font-size:24px;color:{LILAC};margin-top:16px}}
.rows{{position:absolute;left:52px;right:52px;top:var(--top);bottom:130px;display:flex;flex-direction:column;gap:12px;justify-content:center}}
.r{{display:grid;grid-template-columns:142px 1fr auto;align-items:center;background:#16141E;border-radius:10px;min-height:var(--rh);max-height:118px;flex:1}}
.r .d{{font-weight:800;font-size:31px;padding-left:28px;letter-spacing:.01em}}
.r .m{{border-left:4px solid {LILAC}99;padding:10px 0 10px 24px}}
.r .t{{font-weight:800;font-size:40px;line-height:1;text-transform:uppercase;letter-spacing:.005em}}
.r .s{{font-family:Int;font-weight:600;font-size:19px;opacity:.62;margin-top:7px}}
.r .tm{{font-weight:800;font-size:38px;color:{LILAC};padding-right:30px;text-align:right}}
.r .bk{{display:block;font-family:Int;font-weight:800;font-size:14px;letter-spacing:.12em;text-transform:uppercase;color:{CREAM};opacity:.55;margin-top:6px}}
.fr{{display:inline-block;vertical-align:6px;margin-left:12px;font-family:Int;font-weight:800;font-size:15px;letter-spacing:.1em;background:{LILAC};color:{BG};padding:5px 11px;border-radius:999px}}
.ft{{position:absolute;bottom:56px;left:0;right:0;text-align:center;font-size:24px}}
/* end */
.en{{position:absolute;left:64px;right:64px;top:50%;transform:translateY(-50%);text-align:center}}
.en h1{{font-family:Anton;font-weight:400;font-size:170px;line-height:.95}}
.en h1 em{{font-style:normal;color:{LILAC}}}
.en p{{font-family:Int;font-weight:600;font-size:32px;line-height:1.4;margin-top:40px;opacity:.85}}
"""


def page(inner):
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{inner}</body></html>'


def rows_html(items, external=False):
    out = ""
    for i in items:
        free = '<span class="fr">FREE</span>' if i.get("free") else ""
        bk = f'<span class="bk">{"book: " + e(i["book"]) if i.get("book") else ""}</span>' if external else ""
        out += f"""<div class="r"><div class="d">{e(i['day'])}</div>
          <div class="m"><div class="t">{e(i['title'])}{free}</div><div class="s">{e(i['sub'])}</div></div>
          <div class="tm">{e(i['time'])}{bk}</div></div>"""
    return out


def schedule(title, rng, items, foot, external=False):
    n = len(items)
    big = n <= 6
    logo, h2, top = (190, 116, 430) if big else (140, 100, 368)
    return page(f"""<div class="glow"></div>
      <div class="hd" style="top:{56 if big else 44}px"><img class="logo" src="{LOGO}" style="position:static;width:{logo}px;height:{logo}px;margin:0 auto -14px;display:block"><h2 style="font-size:{h2}px">{e(title)}</h2>
      <div class="rng sp">{e(rng)}</div></div>
      <div class="rows" style="--top:{top}px;--rh:60px;bottom:{124 if big else 112}px;gap:{12 if big else 10}px">{rows_html(items, external)}</div>
      <div class="ft sp" style="bottom:{56 if big else 46}px">{e(foot)}</div>""")


def main(src, out):
    d = json.loads(pathlib.Path(src).read_text())
    out = pathlib.Path(out).resolve(); out.mkdir(parents=True, exist_ok=True)
    ours, others = d["f3dez"], d.get("others", [])
    days = len({i["day"] for i in ours})
    free = sum(1 for i in ours if i.get("free"))
    photo = (ROOT / d["cover_photo"]).as_uri()
    slides = [page(f"""<div class="ph" style="background-image:url('{photo}')"></div><div class="fade"></div>
      <img class="logo" src="{LOGO}" style="top:34px;left:44px;width:170px;height:170px">
      <div class="wk sp">week {d['week_num']} — barcelona</div>
      <div class="cv"><div class="dt">{e(d['week_label'])}</div><h1>THIS <em>WEEK</em></h1>
        <div class="stats"><div class="st"><b>{days:02d}</b><span class="sp">days</span></div>
          <div class="st"><b>{len(ours) + len(others):02d}</b><span class="sp">sessions</span></div>
          <div class="st l"><b>{free + sum(1 for i in others if i.get('free')):02d}</b><span class="sp">free</span></div></div>
        <div class="btm"><div class="tags sp">{e(' · '.join(d['sports']))}</div><div class="pill sp">swipe for the plan</div></div></div>""")]
    slides.append(schedule("WEEKLY SCHEDULE", d["range"], ours, "link in bio to join"))
    if others:
        slides.append(schedule("MORE SPORT IN BCN", d["range"], others, "save it · send it to your training buddy", external=True))
    slides.append(page(f"""<div class="glow"></div><img class="logo" src="{LOGO}" style="top:80px;left:50%;margin-left:-110px;width:220px;height:220px">
      <div class="en"><h1>COME TRAIN<br><em>WITH US</em></h1><p>Run · HIIT · HYROX · volley<br>Join the F3DEZ sessions → link in bio<br>@f3dezbarcelona</p></div>"""))
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for k, h in enumerate(slides, 1):
            f = out / f"slide_{k:02d}.html"; f.write_text(h)
            pg.goto(f.as_uri()); pg.wait_for_timeout(400)
            pg.screenshot(path=str(out / f"slide_{k:02d}.png"))
        b.close()
    print(f"rendered {len(slides)} slides: {len(ours)} F3DEZ + {len(others)} other sessions")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
