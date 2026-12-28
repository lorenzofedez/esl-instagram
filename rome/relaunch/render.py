"""Erasmus Roma carousels, relaunch look ("Roma editorial").

Usage:
  python3 rome/relaunch/render.py rome/relaunch/decks/<name>.json <out_dir>

Look: travertine cream, umbrella-pine green, terracotta. Serif headlines
(DM Serif Display), Inter for text. Real photos only (see README.md).

Slide kinds in a deck ("slides": [...]):
  cover    full photo, big serif title           (every template)
  point    number + headline + photo + tip       (template A: tips / mistakes / how-to)
  place    full photo + info card at the bottom  (template B: places / food / weekends)
  quote    photo + one funny line + caption      (template C: relatable / types of people)
  summary  green recap + one clear action        (every template)
The script stops with an error if any text does not fit its box.
"""
import html
import os
import json
import pathlib
import sys

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent.resolve()
REPO = HERE.parent.parent
FONTS = (HERE / "fonts").as_uri()
LOGO = (REPO / "rome" / "logo.png").as_uri()
HANDLE = "@erasmusexchangerome"

CREAM, PINE, TERRA, INK, SAND, PEACH = "#F3ECDF", "#1D3B2E", "#C8552B", "#18160F", "#E4D8C4", "#F2A27E"

e = html.escape


def rich(t):
    """Escape text; *word* becomes the italic accent, newline becomes <br>."""
    out, italic = [], False
    for i, part in enumerate(e(t).split("*")):
        if i:
            italic = not italic
        out.append(f"<i>{part}</i>" if italic and part else part)
    return "".join(out).replace("\n", "<br>")


CSS = f"""
@font-face{{font-family:S;src:url('{FONTS}/DMSerifDisplay-Regular.ttf')}}
@font-face{{font-family:S;font-style:italic;src:url('{FONTS}/DMSerifDisplay-Italic.ttf')}}
@font-face{{font-family:I;font-weight:500;src:url('{FONTS}/inter-latin-500-normal.woff2')}}
@font-face{{font-family:I;font-weight:800;src:url('{FONTS}/inter-latin-800-normal.woff2')}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden}}
body{{font-family:I;font-weight:500;color:{INK};background:{CREAM};position:relative}}
.serif{{font-family:S;font-weight:400;letter-spacing:-.01em}}
.serif i{{font-style:italic;color:{TERRA}}}
.dark .serif i{{color:{PEACH}}}
.bar{{position:absolute;left:64px;right:64px;top:52px;height:64px;display:flex;align-items:center;justify-content:space-between;
  font-weight:800;font-size:22px;letter-spacing:.2em;text-transform:uppercase}}
.bar .r{{display:flex;align-items:center;gap:22px}}
.bar img{{width:64px;height:64px}}
.foot{{position:absolute;left:64px;right:64px;bottom:44px;display:flex;justify-content:space-between;
  font-weight:800;font-size:22px;letter-spacing:.14em;text-transform:uppercase;opacity:.75}}
.photo{{position:absolute;background-size:cover;border-radius:28px;overflow:hidden}}
.credit{{position:absolute;right:14px;bottom:12px;font-size:17px;font-weight:500;color:#fff;opacity:.85;
  text-shadow:0 1px 3px rgba(0,0,0,.6)}}
.fit{{overflow:hidden}}
/* cover */
.cover{{background:#111}}
.cover .bg{{position:absolute;inset:0;background-size:cover}}
.cover .shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,14,10,.45) 0%,rgba(10,14,10,0) 22%,
  rgba(10,14,10,0) 42%,rgba(10,14,10,.86) 78%,rgba(10,14,10,.94) 100%)}}
.cover .bar,.cover .foot{{color:{CREAM}}}
.cover .kick{{position:absolute;left:64px;top:690px;display:inline-block;background:{TERRA};color:#fff;font-weight:800;
  font-size:24px;letter-spacing:.16em;text-transform:uppercase;padding:12px 20px;border-radius:8px}}
/* cover credit sits above the footer */
.cover .credit{{bottom:92px;right:64px}}
.cover h1{{position:absolute;left:64px;right:64px;top:760px;height:380px;color:{CREAM};font-size:112px;line-height:1.0}}
.cover .sub{{position:absolute;left:64px;right:120px;top:1160px;height:110px;color:{CREAM};font-size:34px;line-height:1.35}}
/* point (template A) */
.point .num{{position:absolute;left:58px;top:128px;width:170px;height:190px;font-size:190px;line-height:1;color:{TERRA}}}
.point h2{{position:absolute;left:232px;right:64px;top:150px;height:170px;font-size:72px;line-height:1.02;color:{PINE};
  display:flex;align-items:center}}
.point .photo{{left:64px;right:64px;top:340px;height:520px}}
.point .body{{position:absolute;left:64px;right:64px;top:892px;height:140px;font-size:34px;line-height:1.38}}
.tip{{position:absolute;left:64px;right:64px;top:1052px;height:196px;background:{SAND};border-radius:22px;
  padding:26px 32px 22px;border-left:10px solid {TERRA}}}
.tip b{{display:block;font-weight:800;font-size:22px;letter-spacing:.18em;text-transform:uppercase;color:{TERRA};margin-bottom:10px}}
.tip p{{font-weight:800;font-size:32px;line-height:1.3;height:126px}}
/* place (template B) */
.place{{background:#111}}
.place .bg{{position:absolute;inset:0;background-size:cover}}
.place .shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,14,10,.5) 0%,rgba(10,14,10,0) 20%)}}
.place .bar,.place .bar *{{color:{CREAM}}}
.place .card{{position:absolute;left:40px;right:40px;bottom:40px;height:560px;background:{CREAM};border-radius:30px;padding:44px 52px}}
.place .card .meta{{font-weight:800;font-size:22px;letter-spacing:.18em;text-transform:uppercase;color:{TERRA};height:30px}}
.place .card h2{{font-size:76px;line-height:1.0;color:{PINE};margin:14px 0 16px;height:160px;display:flex;align-items:flex-end}}
.place .card .body{{font-size:32px;line-height:1.38;height:132px}}
.place .card .info{{margin-top:22px;font-weight:800;font-size:28px;line-height:1.35;height:120px;padding-top:20px;border-top:3px solid {SAND}}}
.place .num{{position:absolute;right:76px;top:812px;font-size:120px;line-height:1;color:{TERRA};opacity:.9}}
.place .credit{{bottom:612px;right:54px}}
/* quote (template C) */
.quote .photo{{left:64px;right:64px;top:140px;height:640px}}
.quote .tag{{position:absolute;left:64px;top:812px;font-weight:800;font-size:24px;letter-spacing:.18em;text-transform:uppercase;color:{TERRA}}}
.quote h2{{position:absolute;left:64px;right:64px;top:856px;height:236px;font-size:80px;line-height:1.0;color:{PINE}}}
.quote .body{{position:absolute;left:64px;right:64px;top:1110px;height:140px;font-size:34px;line-height:1.38}}
/* summary */
.summary{{background:{PINE};color:{CREAM}}}
.summary h2{{position:absolute;left:64px;right:64px;top:150px;height:200px;font-size:92px;line-height:1.0}}
.summary ol{{position:absolute;left:64px;right:64px;top:380px;height:560px;list-style:none}}
.summary li{{display:flex;gap:26px;align-items:baseline;font-size:38px;line-height:1.25;padding:18px 0;border-bottom:2px solid rgba(243,236,223,.18)}}
.summary li span{{font-family:S;font-size:52px;color:{PEACH};width:40px;flex:none}}
.summary .cta{{position:absolute;left:64px;right:64px;top:976px;height:230px;background:{TERRA};color:#fff;border-radius:26px;padding:34px 40px}}
.summary .cta b{{display:block;font-family:S;font-weight:400;font-size:54px;line-height:1.05;margin-bottom:12px}}
.summary .cta p{{font-size:30px;line-height:1.35}}
.summary .foot{{color:{CREAM}}}
"""


def bar(i, n, dark=False, label="Erasmus Roma"):
    return (f'<div class="bar"><span>{e(label)}</span><span class="r"><span>{i:02d} / {n:02d}</span>'
            f'<img src="{LOGO}"></span></div>')


def photo_style(s, base):
    pos = s.get("pos", "50% 50%")
    return f"background-image:url('{(REPO / s['photo']).as_uri()}');background-position:{pos}"


def credit(s):
    c = s.get("credit")
    return f'<div class="credit">{e(c)}</div>' if c else ""


def slide_html(deck, s, i, n):
    k = s["kind"]
    if k == "cover":
        inner = (f'<div class="bg" style="{photo_style(s, deck)}"></div><div class="shade"></div>{bar(i, n)}'
                 f'<div class="kick">{e(s["kicker"])}</div>'
                 f'<h1 class="serif fit">{rich(s["title"])}</h1>'
                 f'<div class="sub fit">{rich(s["sub"])}</div>{credit(s)}'
                 f'<div class="foot"><span>{HANDLE}</span><span>swipe &rarr;</span></div>')
    elif k == "point":
        inner = (f'{bar(i, n)}<div class="num serif">{e(str(s["n"]))}</div>'
                 f'<h2 class="serif fit"><span>{rich(s["title"])}</span></h2>'
                 f'<div class="photo" style="{photo_style(s, deck)}">{credit(s)}</div>'
                 f'<div class="body fit">{rich(s["body"])}</div>'
                 f'<div class="tip"><b>{e(s.get("tip_label", "local tip"))}</b><p class="fit">{rich(s["tip"])}</p></div>')
    elif k == "place":
        inner = (f'<div class="bg" style="{photo_style(s, deck)}"></div><div class="shade"></div>{bar(i, n)}{credit(s)}'
                 f'<div class="card"><div class="meta fit">{e(s["meta"])}</div>'
                 f'<h2 class="serif fit"><span>{rich(s["title"])}</span></h2>'
                 f'<div class="body fit">{rich(s["body"])}</div>'
                 f'<div class="info fit">{rich(s["info"])}</div></div>'
                 f'<div class="num serif">{e(str(s["n"]))}</div>')
    elif k == "quote":
        inner = (f'{bar(i, n)}<div class="photo" style="{photo_style(s, deck)}">{credit(s)}</div>'
                 f'<div class="tag">{e(s["tag"])}</div>'
                 f'<h2 class="serif fit">{rich(s["title"])}</h2>'
                 f'<div class="body fit">{rich(s["body"])}</div>')
    elif k == "summary":
        items = "".join(f"<li><span>{j}</span>{rich(t)}</li>" for j, t in enumerate(s["items"], 1))
        inner = (f'{bar(i, n)}<h2 class="serif fit">{rich(s["title"])}</h2><ol class="fit">{items}</ol>'
                 f'<div class="cta"><b>{rich(s["cta_title"])}</b><p>{rich(s["cta"])}</p></div>'
                 f'<div class="foot"><span>{HANDLE}</span><span>save &middot; share</span></div>')
    else:
        raise SystemExit(f"unknown slide kind: {k}")
    dark = k in ("cover", "place", "summary")
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>'
            f'<body class="{k}{" dark" if dark else ""}">{inner}</body></html>')


CHECK = """() => [...document.querySelectorAll('.fit')].filter(el =>
  el.scrollHeight > el.clientHeight + 2 || el.scrollWidth > el.clientWidth + 2).map(el => el.innerText.slice(0, 60))"""


def main():
    deck_path, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    deck = json.loads(deck_path.read_text())
    slides = deck["slides"]
    out.mkdir(parents=True, exist_ok=True)
    tmp = out / "_html"
    tmp.mkdir(exist_ok=True)
    errors = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME") or None)
        page = b.new_page(viewport={"width": 1080, "height": 1350})
        for i, s in enumerate(slides, 1):
            f = tmp / f"slide_{i:02d}.html"
            f.write_text(slide_html(deck, s, i, len(slides)))
            page.goto(f.as_uri())
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(150)
            bad = page.evaluate(CHECK)
            if bad:
                errors.append(f"slide {i}: text does not fit: {bad}")
            page.screenshot(path=str(out / f"slide_{i:02d}.jpg"), type="jpeg", quality=92)
        b.close()
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"{len(slides)} slides -> {out}")


if __name__ == "__main__":
    main()
