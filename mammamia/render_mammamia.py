"""Mamma Mia BCN weekly carousel (@mammamiasbcn) - "Mamma mia, che settimana!".
Bold tricolore style: big Anton type, slides alternate green / cream / red. Deliberately different from ESL / F3DEZ.
Usage: python3 render_mammamia.py week.json out_dir/
Slides: 1 cover · 2 aperitivi + cultura · 3 sport + feste · 4 mangia come a casa · 5 end
"""
import json, sys, html, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).parent.resolve()
e = html.escape
F = (ROOT / "fonts").as_uri()
GREEN, CREAM, RED, YELLOW, INK = "#0E5C3A", "#FFF7E8", "#C8102E", "#F4C542", "#1A1A1A"
LABELS = {"antipasti": "Aperitivi e incontri", "primi": "Cultura, musica e cinema",
          "secondi": "Sport e partite", "dolci": "Feste e serate"}

CSS = f"""
@font-face{{font-family:A;src:url('{F}/anton.woff2')}}
@font-face{{font-family:I;src:url('{F}/inter-600.woff2');font-weight:600}}
@font-face{{font-family:I;src:url('{F}/inter-800.woff2');font-weight:800}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden;font-family:I}}
.flag{{position:absolute;left:0;right:0;top:0;height:300px;
  background:linear-gradient(90deg,{GREEN} 0 33.33%,{CREAM} 33.33% 66.66%,{RED} 66.66%);clip-path:polygon(0 0,100% 0,100% 62%,0 100%)}}
.sp{{font-weight:800;letter-spacing:.28em;text-transform:uppercase}}
.cv{{position:absolute;left:70px;right:70px;top:390px}}
.cv .k{{font-size:26px;color:{YELLOW}}}
.cv h1{{font-family:A;font-weight:400;font-size:196px;line-height:.88;margin-top:22px;text-transform:uppercase}}
.cv h1 i{{font-style:normal;color:{YELLOW}}}
.cv p{{font-weight:600;font-size:36px;line-height:1.35;margin-top:36px;max-width:680px}}
.swipe{{position:absolute;right:70px;bottom:70px;background:{YELLOW};color:{INK};font-size:22px;padding:16px 24px}}
.hd{{position:absolute;left:70px;right:70px;top:80px}}
.hd h2{{font-family:A;font-weight:400;font-size:120px;line-height:.9;text-transform:uppercase}}
.hd .k{{font-size:20px;margin-bottom:14px}}
.list{{position:absolute;left:70px;right:70px;top:300px;bottom:130px;display:flex;flex-direction:column;justify-content:center}}
.grp{{font-size:19px;margin:12px 0 14px}}
.row{{display:flex;gap:26px;align-items:center;margin-bottom:22px}}
.when{{flex:0 0 150px;background:{YELLOW};color:{INK};text-align:center;padding:12px 6px;transform:rotate(-2deg)}}
.when b{{display:block;font-family:A;font-weight:400;font-size:38px;line-height:1;text-transform:uppercase}}
.when span{{display:block;font-weight:800;font-size:20px;margin-top:4px}}
.tx .t{{font-family:A;font-size:50px;line-height:1.02;text-transform:uppercase}}
.tx .s{{font-weight:600;font-size:24px;line-height:1.3;margin-top:4px;opacity:.85}}
.tx .s b{{font-weight:800;letter-spacing:.1em;font-size:17px;margin-left:8px;text-transform:uppercase}}
.ours{{display:inline-block;font-family:I;font-weight:800;font-size:15px;letter-spacing:.14em;background:{YELLOW};color:{INK};padding:5px 9px;margin-left:12px;vertical-align:12px}}
.foot{{position:absolute;left:70px;right:70px;bottom:60px;font-size:17px;opacity:.75}}
.en{{position:absolute;left:70px;right:70px;top:50%;transform:translateY(-50%)}}
.en h1{{font-family:A;font-weight:400;font-size:190px;line-height:.88;text-transform:uppercase}}
.en p{{font-weight:600;font-size:34px;line-height:1.45;margin-top:36px}}
.en .cta{{display:inline-block;margin-top:44px;background:{RED};color:{CREAM};font-size:22px;padding:18px 28px}}
"""


def page(inner, bg, fg, flag=False):
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>'
            f'<body style="background:{bg};color:{fg}">{"<div class=flag></div>" if flag else ""}{inner}</body></html>')


def row(i, accent):
    ours = '<span class="ours">NOSTRO</span>' if i.get("mine") else ""
    bk = i.get("book", "")
    book = f'<b style="color:{accent}">{e(bk)}</b>' if bk else ""
    return (f'<div class="row"><div class="when"><b>{e(i.get("day", ""))}</b><span>{e(i.get("time", "") or "—")}</span></div>'
            f'<div class="tx"><div class="t">{e(i["title"])}{ours}</div><div class="s">{e(i["sub"])}{book}</div></div></div>')


def events_slide(keys, ev, title, kicker, bg, fg, accent, foot):
    body = ""
    for k in keys:
        its = [x for x in ev if x.get("course") == k]
        if its:
            body += f'<div class="grp sp" style="color:{accent}">{LABELS[k]}</div>' + "".join(row(x, accent) for x in its)
    return page(f'<div class="hd"><div class="k sp" style="color:{accent}">{e(kicker)}</div><h2>{title}</h2></div>'
                f'<div class="list">{body}</div><div class="foot sp">{e(foot)}</div>', bg, fg)


def main(src, out):
    d = json.loads(pathlib.Path(src).read_text())
    out = pathlib.Path(out).resolve(); out.mkdir(parents=True, exist_ok=True)
    ev = d["events"]
    wl = d["week_label"]
    slides = [page(f"""<div class="cv"><div class="k sp">Mamma Mia BCN · {e(wl)}</div>
        <h1>Mamma mia,<br><i>che</i> settimana!</h1><p>{e(d['hook'])}</p></div>
        <div class="swipe sp">scorri →</div>""", GREEN, CREAM, flag=True)]
    slides.append(events_slide(["antipasti", "primi"], ev, "Cosa si fa", wl, CREAM, INK, RED, "continua →"))
    slides.append(events_slide(["secondi", "dolci"], ev, "E poi…", wl, RED, CREAM, YELLOW, "pagamento solo sui siti ufficiali"))
    food = [{**f, "day": f"{k:02d}", "time": f.get("day", "")} for k, f in enumerate(d["food"], 1)]
    slides.append(page(f"""<div class="hd"><div class="k sp" style="color:{YELLOW}">{e(d.get('food_sub', 'dove mangiare come a casa'))}</div>
        <h2>Mangia come<br>a casa</h2></div><div class="list" style="top:380px">{''.join(row(f, YELLOW) for f in food)}</div>
        <div class="foot sp">salva il post · mandalo a chi ha fame</div>""", GREEN, CREAM))
    slides.append(page(f"""<div class="en"><div class="sp" style="color:{RED};font-size:24px">Italiani a Barcellona</div>
        <h1 style="margin-top:20px">Benvenuto<br><span style="color:{RED}">a casa.</span></h1>
        <p>Ogni lunedì la tua settimana italiana:<br>eventi, cibo vero, gente come te.<br>¡Vamos!</p>
        <div class="cta sp">entra nella community → link in bio</div></div>""", CREAM, INK, flag=False))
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
