"""Mamma Mia BCN weekly carousel (@mammamiasbcn) - "Il menù della settimana".
Italian trattoria-menu style (cream paper, serif, checked tablecloth), deliberately different from ESL / F3DEZ.
Usage: python3 render_mammamia.py week.json out_dir/
Slides: 1 cover · 2 antipasti + primi · 3 secondi + dolci · 4 la carta (where to eat) · 5 end
"""
import json, sys, html, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).parent.resolve()
e = html.escape
F = (ROOT / "fonts").as_uri()
PAPER, INK, RED, GREEN, SOFT = "#F7F0E1", "#2B1D14", "#C8322B", "#1F6B3E", "#8A7663"
COURSES = [("antipasti", "Antipasti", "aperitivi e incontri"), ("primi", "Primi", "cultura, musica e cinema"),
           ("secondi", "Secondi", "sport e partite"), ("dolci", "Dolci", "feste e serate")]
ROMAN = ["I", "II", "III", "IV", "V", "VI"]

CSS = f"""
@font-face{{font-family:Play;src:url('{F}/playfair-900-normal.woff2');font-weight:900}}
@font-face{{font-family:Play;src:url('{F}/playfair-700-normal.woff2');font-weight:700}}
@font-face{{font-family:Play;src:url('{F}/playfair-700-italic.woff2');font-weight:700;font-style:italic}}
@font-face{{font-family:Play;src:url('{F}/playfair-900-italic.woff2');font-weight:900;font-style:italic}}
@font-face{{font-family:Int;src:url('{F}/inter-600.woff2');font-weight:600}}
@font-face{{font-family:Int;src:url('{F}/inter-800.woff2');font-weight:800}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden;background:{PAPER};color:{INK};font-family:Play}}
body{{background-image:radial-gradient(#00000008 1px,transparent 1px);background-size:6px 6px}}
.cloth{{position:absolute;left:0;right:0;height:56px;background-color:#fff;
  background-image:linear-gradient(90deg,{RED}aa 50%,transparent 50%),linear-gradient({RED}aa 50%,transparent 50%);
  background-size:56px 56px}}
.frame{{position:absolute;left:44px;right:44px;top:92px;bottom:92px;border:3px solid {INK};outline:1px solid {INK};outline-offset:-12px}}
.sp{{font-family:Int;font-weight:800;letter-spacing:.24em;text-transform:uppercase}}
.wm{{text-align:center;font-style:italic;font-weight:900;font-size:40px;color:{RED}}}
.wm small{{display:block;font-family:Int;font-style:normal;font-weight:800;font-size:15px;letter-spacing:.3em;color:{INK};margin-top:6px}}
.orn{{text-align:center;color:{GREEN};font-size:30px;letter-spacing:.4em;margin:18px 0}}
.cv{{position:absolute;left:96px;right:96px;top:150px;bottom:150px;display:flex;flex-direction:column;justify-content:center;text-align:center}}
.cv .k{{font-size:18px;color:{GREEN}}}
.cv h1{{font-weight:900;font-size:138px;line-height:.95;margin-top:22px;letter-spacing:-.01em}}
.cv h1 i{{color:{RED};font-weight:900}}
.cv .dt{{font-style:italic;font-weight:700;font-size:56px;margin-top:26px}}
.cv .hook{{font-family:Int;font-weight:600;font-size:28px;line-height:1.4;margin:30px auto 0;max-width:760px;color:{SOFT}}}
.stamp{{position:absolute;right:76px;top:126px;width:150px;height:150px;border:3px solid {GREEN};border-radius:50%;color:{GREEN};
  display:flex;align-items:center;justify-content:center;text-align:center;transform:rotate(12deg);font-family:Int;font-weight:800;font-size:14px;letter-spacing:.12em;line-height:1.35;background:{PAPER}}}
.swipe{{font-size:17px;color:{RED};margin-top:40px}}
.menu{{position:absolute;left:100px;right:100px;top:150px;bottom:170px;display:flex;flex-direction:column;justify-content:center}}
.course{{margin:6px 0 16px}}
.course h3{{text-align:center;font-weight:900;font-style:italic;font-size:62px;color:{RED};line-height:1}}
.course .cs{{text-align:center;font-size:15px;color:{SOFT};margin:8px 0 18px}}
.it{{margin:0 0 18px}}
.it .row{{display:flex;align-items:baseline;gap:12px}}
.it .n{{font-weight:700;font-size:35px;white-space:nowrap}}
.it .dots{{flex:1;min-width:20px;border-bottom:3px dotted {INK}55;transform:translateY(-8px)}}
.it .w{{font-family:Int;font-weight:800;font-size:22px;white-space:nowrap;color:{GREEN}}}
.it .s{{font-style:italic;font-weight:700;font-size:23px;color:{SOFT};margin-top:4px}}
.it .s b{{font-family:Int;font-style:normal;font-weight:800;font-size:14px;letter-spacing:.12em;color:{RED};margin-left:10px}}
.ours{{display:inline-block;font-family:Int;font-weight:800;font-size:13px;letter-spacing:.14em;color:#fff;background:{GREEN};padding:5px 9px;border-radius:4px;margin-left:12px;vertical-align:8px}}
.foot{{position:absolute;left:0;right:0;bottom:124px;text-align:center;font-size:15px;color:{SOFT}}}
.en{{position:absolute;left:96px;right:96px;top:50%;transform:translateY(-50%);text-align:center}}
.en h1{{font-weight:900;font-size:128px;line-height:.95}}
.en h1 i{{color:{RED}}}
.en p{{font-family:Int;font-weight:600;font-size:30px;line-height:1.5;margin-top:34px;color:{SOFT}}}
.en .cta{{display:inline-block;margin-top:40px;background:{RED};color:#fff;font-size:18px;padding:18px 30px;border-radius:6px}}
"""


def page(inner):
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
            f'<div class="cloth" style="top:0"></div><div class="cloth" style="bottom:0"></div><div class="frame"></div>{inner}</body></html>')


def item(i):
    ours = '<span class="ours">NOSTRO</span>' if i.get("mine") else ""
    when = " · ".join(x for x in [i.get("day", ""), i.get("time", "")] if x)
    bk = i.get("book", "")
    book = f"<b>{e(bk.upper())}</b>" if bk else ""
    return (f'<div class="it"><div class="row"><div class="n">{e(i["title"])}{ours}</div><div class="dots"></div>'
            f'<div class="w">{e(when)}</div></div><div class="s">{e(i["sub"])}{book}</div></div>')


def course_block(key, events):
    k = dict((c[0], c) for c in COURSES)[key]
    its = [x for x in events if x.get("course") == key]
    if not its:
        return ""
    return f'<div class="course"><h3>{k[1]}</h3><div class="cs sp">{k[2]}</div>{"".join(item(x) for x in its)}</div>'


def menu_slide(keys, events, foot):
    return page(f'<div class="menu">{"".join(course_block(k, events) for k in keys)}</div><div class="foot sp">{e(foot)}</div>')


def main(src, out):
    d = json.loads(pathlib.Path(src).read_text())
    out = pathlib.Path(out).resolve(); out.mkdir(parents=True, exist_ok=True)
    ev = d["events"]
    slides = [page(f"""<div class="stamp">ITALIANI<br>A BARCELLONA<br>· N. {d['week_num']} ·</div>
      <div class="cv"><div class="wm">Mamma Mia BCN<small>trattoria di eventi</small></div><div class="orn">✦ ✦ ✦</div>
        <div class="k sp">il menù della settimana</div>
        <h1>Cosa si fa<br><i>questa settimana</i></h1>
        <div class="dt">{e(d['week_label'])}</div>
        <div class="hook">{e(d['hook'])}</div>
        <div class="swipe sp">sfoglia il menù →</div></div>""")]
    slides.append(menu_slide(["antipasti", "primi"], ev, "il menù continua →"))
    slides.append(menu_slide(["secondi", "dolci"], ev, "pagamento solo sui siti ufficiali"))
    carta = "".join(item({**f, "title": f"{ROMAN[k]}. {f['title']}"}) for k, f in enumerate(d["food"]))
    slides.append(page(f"""<div class="menu"><div class="course"><h3>{e(d.get('food_title', 'La carta'))}</h3>
      <div class="cs sp">{e(d.get('food_sub', 'dove mangiare come a casa'))}</div>{carta}</div></div>
      <div class="foot sp">salva il post · mandalo a chi ha fame</div>"""))
    slides.append(page(f"""<div class="en"><div class="wm">Mamma Mia BCN<small>italiani a barcellona</small></div><div class="orn">✦ ✦ ✦</div>
      <h1>Benvenuto<br><i>a casa.</i></h1>
      <p>Ogni lunedì il menù della settimana:<br>eventi, cibo vero, gente come te.<br>¡Vamos, che si mangia!</p>
      <div class="cta sp">entra nella community → link in bio</div></div>"""))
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
