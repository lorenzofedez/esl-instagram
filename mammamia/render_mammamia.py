"""Mamma Mia BCN weekly carousel (@mammamiasbcn) - Italians in Barcelona.
Usage: python3 render_mammamia.py week.json out_dir/
Slides: 1 cover "LA TUA SETTIMANA ITALIANA" · 2 COSA FARE · 3 MANGIA COME A CASA · 4 end
Language: Italian with a touch of Spanish.
"""
import json, sys, html, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).parent.resolve()
e = html.escape
F = (ROOT / "fonts").as_uri()
CREAM, GREEN, RED, BG, CARD = "#F6F0E4", "#4CC27E", "#F0564A", "#0E1712", "#18241D"

CSS = f"""
@font-face{{font-family:Anton;src:url('{F}/anton.woff2')}}
@font-face{{font-family:Bar;src:url('{F}/barlow-700.woff2');font-weight:700}}
@font-face{{font-family:Bar;src:url('{F}/barlow-800.woff2');font-weight:800}}
@font-face{{font-family:Ser;src:url('{F}/serif-italic.woff2');font-style:italic}}
@font-face{{font-family:Int;src:url('{F}/inter-600.woff2');font-weight:600}}
@font-face{{font-family:Int;src:url('{F}/inter-800.woff2');font-weight:800}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden;background:{BG};color:{CREAM};font-family:Bar}}
.sp{{font-family:Int;font-weight:800;letter-spacing:.2em;text-transform:uppercase}}
.flag{{position:absolute;left:0;right:0;height:14px;display:flex}} .flag i{{flex:1}}
.flag i:nth-child(1){{background:{GREEN}}} .flag i:nth-child(2){{background:{CREAM}}} .flag i:nth-child(3){{background:{RED}}}
.wm{{position:absolute;top:66px;left:64px;font-family:Anton;font-size:44px;letter-spacing:.02em}}
.wm b{{color:{RED};font-weight:400}}
.wk{{position:absolute;top:82px;right:64px;font-size:18px;opacity:.75}}
.glow{{position:absolute;inset:0;background:radial-gradient(900px 700px at 85% 10%,#1f5a3a55,transparent 70%),radial-gradient(700px 600px at 0% 100%,#5a1f1f44,transparent 70%)}}
.ph{{position:absolute;inset:0;background-size:cover;background-position:center;filter:brightness(.55) saturate(1.1)}}
.cv{{position:absolute;left:64px;right:64px;bottom:96px}}
.cv .dt{{font-family:Ser;font-style:italic;font-size:76px;line-height:1;margin-bottom:10px}}
.cv h1{{font-family:Anton;font-weight:400;font-size:178px;line-height:.9;letter-spacing:-.005em}}
.cv h1 .cg{{color:{GREEN}}} .cv h1 .cr{{color:{RED}}}
.cv .sub{{font-family:Int;font-weight:600;font-size:30px;line-height:1.35;margin-top:34px;opacity:.9;max-width:860px}}
.btm{{display:flex;justify-content:space-between;align-items:center;margin-top:44px}}
.btm .tags{{font-size:16px;opacity:.85}}
.pill{{background:{RED};color:#fff;font-size:17px;padding:16px 26px;border-radius:999px}}
.hd{{position:absolute;left:64px;right:64px;top:84px}}
.hd .k{{font-size:20px;color:{GREEN}}}
.hd h2{{font-family:Anton;font-weight:400;font-size:112px;line-height:.95;margin-top:10px}}
.hd .rng{{font-family:Ser;font-style:italic;font-size:44px;margin-top:6px;opacity:.9}}
.rows{{position:absolute;left:52px;right:52px;top:390px;bottom:130px;display:flex;flex-direction:column;gap:12px;justify-content:center}}
.r{{display:grid;grid-template-columns:150px 1fr auto;align-items:center;background:{CARD};border-radius:12px;flex:1;max-height:128px;border-left:6px solid var(--c)}}
.r .d{{font-weight:800;font-size:30px;padding-left:24px;line-height:1.05}}
.r .d small{{display:block;font-family:Int;font-weight:600;font-size:18px;opacity:.6;margin-top:4px}}
.r .m{{padding:10px 0 10px 4px}}
.r .t{{font-weight:800;font-size:38px;line-height:1.02;text-transform:uppercase}}
.r .s{{font-family:Int;font-weight:600;font-size:19px;opacity:.65;margin-top:7px}}
.r .bk{{font-family:Int;font-weight:800;font-size:15px;letter-spacing:.12em;text-transform:uppercase;padding:10px 16px;border-radius:999px;margin-right:24px;border:2px solid {CREAM}55;white-space:nowrap}}
.r .bk.lib{{background:{RED};border-color:{RED};color:#fff}}
.ours{{display:inline-block;vertical-align:6px;margin-left:12px;font-family:Int;font-weight:800;font-size:14px;letter-spacing:.1em;background:{GREEN};color:{BG};padding:5px 10px;border-radius:999px}}
.ft{{position:absolute;bottom:56px;left:64px;right:64px;font-size:22px;opacity:.85}}
.en{{position:absolute;left:64px;right:64px;top:50%;transform:translateY(-50%)}}
.en h1{{font-family:Anton;font-weight:400;font-size:150px;line-height:.95}}
.en h1 .g{{color:{GREEN}}}
.en p{{font-family:Int;font-weight:600;font-size:34px;line-height:1.45;margin-top:40px;opacity:.9}}
.en .pill{{display:inline-block;margin-top:44px;font-size:20px}}
"""


def page(inner, flag_top=True):
    fl = '<div class="flag" style="top:0"><i></i><i></i><i></i></div>' if flag_top else '<div class="flag" style="bottom:0"><i></i><i></i><i></i></div>'
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{inner}{fl}</body></html>'


def rows(items, color):
    out = ""
    for i in items:
        ours = '<span class="ours">NOSTRO</span>' if i.get("mine") else ""
        bk = i.get("book", "")
        cls = "bk lib" if bk.upper() == "LINK IN BIO" else "bk"
        chip = f'<div class="{cls}">{e(bk)}</div>' if bk else "<div></div>"
        when = e(i.get("day", "")) + (f"<small>{e(i['time'])}</small>" if i.get("time") else "")
        out += f"""<div class="r" style="--c:{color}"><div class="d">{when}</div>
          <div class="m"><div class="t">{e(i['title'])}{ours}</div><div class="s">{e(i['sub'])}</div></div>{chip}</div>"""
    return out


def list_slide(kicker, title, rng, items, color, foot):
    return page(f"""<div class="glow"></div><div class="hd"><div class="k sp">{e(kicker)}</div><h2>{e(title)}</h2><div class="rng">{e(rng)}</div></div>
      <div class="rows">{rows(items, color)}</div><div class="ft sp">{e(foot)}</div>""")


def main(src, out):
    d = json.loads(pathlib.Path(src).read_text())
    out = pathlib.Path(out).resolve(); out.mkdir(parents=True, exist_ok=True)
    photo = d.get("cover_photo")
    bgimg = f'<div class="ph" style="background-image:url(\'{(ROOT / photo).as_uri()}\')"></div>' if photo else ""
    slides = [page(f"""<div class="glow"></div>{bgimg}
      <div class="wm">MAMMA MIA <b>BCN</b></div><div class="wk sp">settimana {d['week_num']}</div>
      <div class="cv"><div class="dt">{e(d['week_label'])}</div>
        <h1>LA TUA<br><span class="cg">SETTIMANA</span><br><span class="cr">ITALIANA</span></h1>
        <div class="sub">{e(d['hook'])}</div>
        <div class="btm"><div class="tags sp">{e(' · '.join(d['tags']))}</div><div class="pill sp">scorri →</div></div></div>""")]
    slides.append(list_slide("la settimana", "COSA FARE", d["week_label"], d["events"], GREEN, "gli eventi nostri → link in bio"))
    slides.append(list_slide("i posti del mese", d.get("food_title", "MANGIA COME A CASA"), d.get("food_sub", "i posti del mese"), d["food"], RED, "salva il post · mandalo a chi ha fame"))
    slides.append(page(f"""<div class="glow"></div><div class="wm">MAMMA MIA <b>BCN</b></div>
      <div class="en"><h1>BENVENUTO<br><span class="g">A CASA.</span></h1>
      <p>La community degli italiani a Barcellona.<br>Eventi, cibo vero, consigli per sistemarti.<br>¡Vamos!</p>
      <div class="pill sp">entra nel gruppo → link in bio</div></div>""", flag_top=False))
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for k, h in enumerate(slides, 1):
            f = out / f"slide_{k:02d}.html"; f.write_text(h)
            pg.goto(f.as_uri()); pg.wait_for_timeout(400)
            pg.screenshot(path=str(out / f"slide_{k:02d}.png"))
        b.close()
    print(f"rendered {len(slides)} slides")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
