"""Mamma Mia BCN weekly carousel (@mammamiasbcn) - "Mamma mias, che settimana!".
Bold tricolore style: big Anton type, slides alternate green / cream / red. Deliberately different from ESL / F3DEZ.
Usage: python3 render_mammamia.py week.json out_dir/
Slides: 1 cover · mangia come a casa · sport · nightlife · creative · social (empty categories skipped) · end
"""
import json, sys, html, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).parent.resolve()
e = html.escape
F = (ROOT / "fonts").as_uri()
GREEN, CREAM, RED, YELLOW, INK = "#0E5C3A", "#FFF7E8", "#C8102E", "#F4C542", "#1A1A1A"
F3BG, VIOLET, LILAC = "#0C0B10", "#6B3BFF", "#E59BFF"  # F3DEZ Barcelona colours (friendsinbarcelona.com), nightlife slide
# category key -> (title, kicker, bg, fg, accent)
# category key -> (title, kicker, bg, fg, accent, note)
CATS = [("sport", "Sport", "allenarsi, correre, tifare", RED, CREAM, YELLOW, ""),
        ("nightlife", "Nightlife", "concerti e serate", F3BG, CREAM, LILAC,
         "Tutte le serate della settimana → F3DEZ Nightlife su friendsinbarcelona.com"),
        ("creative", "Creative", "cinema, arte e mercatini", GREEN, CREAM, YELLOW, ""),
        ("social", "Social", "aperitivi, scambi e gente nuova", CREAM, INK, RED, "")]
OLD = {"antipasti": "social", "primi": "creative", "secondi": "sport", "dolci": "nightlife"}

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
.hd h2{{font-family:A;font-weight:400;font-size:150px;line-height:.9;text-transform:uppercase}}
.hd .k{{font-size:20px;margin-bottom:14px}}
.list{{position:absolute;left:70px;right:70px;top:290px;bottom:200px;display:flex;flex-direction:column;justify-content:center}}
.grp{{font-size:19px;margin:12px 0 14px}}
.row{{display:flex;gap:30px;align-items:center;margin-bottom:46px}}
.when{{flex:0 0 176px;background:{YELLOW};color:{INK};text-align:center;padding:12px 6px;transform:rotate(-2deg)}}
.when b{{display:block;font-family:A;font-weight:400;font-size:46px;line-height:1;text-transform:uppercase}}
.when span{{display:block;font-weight:800;font-size:24px;margin-top:4px}}
.tx .t{{font-family:A;font-size:66px;line-height:1.02;text-transform:uppercase}}
.tx .s{{font-weight:600;font-size:28px;line-height:1.3;margin-top:4px;opacity:.85}}
.tx .s b{{font-weight:800;letter-spacing:.1em;font-size:19px;margin-left:8px;text-transform:uppercase}}
.ours{{display:inline-block;font-family:I;font-weight:800;font-size:15px;letter-spacing:.14em;background:{YELLOW};color:{INK};padding:5px 9px;margin-left:12px;vertical-align:12px}}
.compact .row{{margin-bottom:26px}}.compact .tx .t{{font-size:54px}}.compact .when b{{font-size:40px}}
.note{{position:absolute;left:70px;right:70px;bottom:110px;background:#1A1A1A;color:#FFF7E8;font-weight:800;font-size:26px;line-height:1.3;padding:20px 26px;border-left:10px solid #F4C542}}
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


def cat_slide(cat, its, wl, foot):
    key, title, kicker, bg, fg, accent, note = cat
    nb = f'<div class="note">{e(note)}</div>' if note else ""
    theme = ""
    if key == "nightlife":
        theme = (f"<style>.hd h2{{color:{LILAC};text-shadow:0 0 40px {VIOLET}aa}}.when{{background:{VIOLET};color:#fff}}"
                 f".ours{{background:{LILAC};color:{F3BG}}}.note{{background:{VIOLET};border-left-color:{LILAC};border-radius:14px}}"
                 f"body{{background:radial-gradient(900px 600px at 50% -10%,{VIOLET}55,transparent 70%),{F3BG}!important}}</style>")
    compact = " compact" if len(its) > 3 else ""
    return page(f'<div class="hd"><div class="k sp" style="color:{accent}">{e(wl)} · {e(kicker)}</div><h2>{title}</h2></div>'
                f'<div class="list{compact}">{"".join(row(x, accent) for x in its)}</div>{nb}<div class="foot sp">{e(foot)}</div>{theme}', bg, fg)


def main(src, out):
    d = json.loads(pathlib.Path(src).read_text())
    out = pathlib.Path(out).resolve(); out.mkdir(parents=True, exist_ok=True)
    ev = d["events"]
    wl = d["week_label"]
    slides = [page(f"""<div class="cv"><div class="k sp">Mamma Mias BCN · {e(wl)}</div>
        <h1>Mamma mias,<br><i>che</i> settimana!</h1><p>{e(d['hook'])}</p></div>
        <div class="swipe sp">scorri →</div>""", GREEN, CREAM, flag=True)]
    food = [{**f, "day": f"{k:02d}", "time": f.get("day", "")} for k, f in enumerate(d["food"], 1)]
    slides.append(page(f"""<div class="hd"><div class="k sp" style="color:{RED}">{e(wl)} · {e(d.get('food_sub', 'dove mangiare come a casa'))}</div>
        <h2>Mangia come<br>a casa</h2></div><div class="list compact" style="top:420px">{''.join(row(f, RED) for f in food)}</div>
        <div class="foot sp">salva il post · scorri per gli eventi →</div>""", CREAM, INK))
    for cat in CATS:
        its = [x for x in ev if OLD.get(x.get("course"), x.get("course")) == cat[0]]
        if its:
            slides.append(cat_slide(cat, its, wl, "pagamento solo sui siti ufficiali · scorri →"))
    slides.append(page(f"""<div class="en"><div class="sp" style="color:{YELLOW};font-size:24px">Mamma Mias BCN · per tutti</div>
        <h1 style="margin-top:20px">Benvenuto<br><span style="color:{YELLOW}">a casa.</span></h1>
        <p>Ogni lunedì la settimana a Barcellona:<br>eventi, cucina italiana vera, gente nuova.<br>¡Vente, que hay sitio para todos!</p>
        <div class="cta sp" style="background:{YELLOW};color:{INK}">entra nella community → link in bio</div></div>""", RED, CREAM, flag=False))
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
