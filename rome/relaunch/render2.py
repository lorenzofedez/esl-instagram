"""Erasmus Roma carousels, version 2 look ("Roma street").

Usage:
  CHROME=/path/to/chrome python3 rome/relaunch/render2.py rome/relaunch/decks/<name>.json <out_dir>

Big real photos, short text, handmade touches (stickers, tape, a polaroid,
handwritten notes). Colours: terracotta, paper white, ink, and the sky blue
of the Erasmus Roma logo. Fonts: Bricolage Grotesque (titles), Inter (text),
Caveat (handwritten notes). Each slide picks its own layout, so a carousel
never repeats the same slide five times.

Slide kinds ("slides": [...]):
  cover     full photo, sticker, big title
  full      full photo, number sticker, title on tape, one dark line of text
  polaroid  paper background, tilted polaroid with a handwritten caption
  bubble    full close-up photo with a speech bubble ("say this")
  split     photo on top, dark panel below with text and a handwritten tip
  summary   terracotta recap with one clear action
Text in *stars* is highlighted. The script stops if any text does not fit.
"""
import html
import json
import os
import pathlib
import sys

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent.resolve()
REPO = HERE.parent.parent
FONTS = (HERE / "fonts").as_uri()
LOGO = (REPO / "rome" / "logo.png").as_uri()
HANDLE = "@erasmusexchangerome"
TERRA, PAPER, INK, SKY = "#E2572B", "#FBF7F0", "#151412", "#59CBFF"
e = html.escape


def rich(t):
    out, on = [], False
    for i, part in enumerate(e(t).split("*")):
        if i:
            on = not on
        out.append(f'<mark>{part}</mark>' if on and part else part)
    return "".join(out).replace("\n", "<br>")


CSS = f"""
@font-face{{font-family:B;src:url('{FONTS}/BricolageGrotesque.ttf');font-weight:200 800}}
@font-face{{font-family:H;src:url('{FONTS}/Caveat.ttf');font-weight:400 700}}
@font-face{{font-family:I;font-weight:500;src:url('{FONTS}/inter-latin-500-normal.woff2')}}
@font-face{{font-family:I;font-weight:800;src:url('{FONTS}/inter-latin-800-normal.woff2')}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden}}
body{{font-family:I;font-weight:500;color:{INK};background:{PAPER};position:relative}}
.t{{font-family:B;font-weight:800;letter-spacing:-.025em;font-variation-settings:"opsz" 96}}
mark{{background:none;color:{TERRA}}}
.hand{{font-family:H;font-weight:700}}
.bg{{position:absolute;inset:0;background-size:cover}}
.top{{position:absolute;left:56px;right:56px;top:48px;display:flex;justify-content:space-between;align-items:center;
  font-weight:800;font-size:22px;letter-spacing:.06em;color:#fff;text-shadow:0 1px 8px rgba(0,0,0,.45)}}
.top img{{width:92px;height:92px;filter:drop-shadow(0 2px 6px rgba(0,0,0,.35))}}
.top.ink{{color:{INK};text-shadow:none}}
.top.ink img{{filter:none}}
.fit{{overflow:hidden}}
.sticker{{position:absolute;background:{TERRA};color:#fff;font-family:B;font-weight:800;border-radius:14px;
  box-shadow:0 6px 18px rgba(0,0,0,.25)}}
.num{{position:absolute;width:150px;height:150px;border-radius:50%;background:{TERRA};color:#fff;font-family:B;font-weight:800;
  font-size:96px;display:flex;align-items:center;justify-content:center;transform:rotate(-8deg);box-shadow:0 6px 18px rgba(0,0,0,.25)}}
.tape{{position:absolute;background:{PAPER};padding:22px 30px 24px;box-shadow:0 8px 22px rgba(0,0,0,.28)}}
/* cover */
.cover .shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.35) 0%,rgba(0,0,0,0) 20%,rgba(0,0,0,0) 45%,rgba(0,0,0,.78) 80%,rgba(0,0,0,.86) 100%)}}
.cover .sticker{{left:56px;top:700px;font-size:40px;padding:12px 24px 16px;transform:rotate(-4deg)}}
.cover h1{{position:absolute;left:56px;right:56px;top:790px;height:420px;color:#fff;font-size:118px;line-height:.95}}
.cover h1 mark{{color:{SKY}}}
.cover .note{{position:absolute;right:60px;bottom:52px;color:#fff;font-size:52px;transform:rotate(-3deg)}}
.cover .handle{{position:absolute;left:56px;bottom:64px;color:#fff;font-weight:800;font-size:24px;opacity:.85}}
/* full */
.full .shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.35) 0%,rgba(0,0,0,0) 22%,rgba(0,0,0,0) 55%,rgba(0,0,0,.55) 100%)}}
.full .num{{left:56px;top:170px}}
.full .tape{{left:48px;right:90px;top:840px;transform:rotate(-1.6deg)}}
.full .tape h2{{font-size:76px;line-height:1.0;height:164px;display:flex;align-items:center}}
.full .line{{position:absolute;left:64px;right:64px;top:1050px;background:{INK};color:#fff;padding:24px 30px;font-size:34px;
  line-height:1.35;height:146px}}
.full .note{{position:absolute;left:70px;right:70px;top:1210px;color:#fff;font-size:44px;height:60px;text-shadow:0 2px 8px rgba(0,0,0,.6)}}
/* polaroid */
.polaroid h2{{position:absolute;left:230px;right:56px;top:170px;height:200px;font-size:78px;line-height:.98;display:flex;align-items:center}}
.polaroid .num{{left:56px;top:190px}}
.polaroid .frame{{position:absolute;left:110px;top:420px;width:860px;height:860px;background:#fff;padding:30px 30px 0;
  transform:rotate(2.2deg);box-shadow:0 18px 40px rgba(0,0,0,.22)}}
.polaroid .frame .ph{{width:800px;height:640px;background-size:cover}}
.polaroid .frame .cap{{font-size:50px;line-height:1.08;padding:18px 6px 0;height:160px}}
.polaroid .small{{position:absolute;left:56px;right:56px;top:1296px;font-size:26px;opacity:.7}}
/* bubble */
.bubble .shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.7) 0%,rgba(0,0,0,.45) 22%,rgba(0,0,0,0) 38%,rgba(0,0,0,0) 60%,rgba(0,0,0,.75) 100%)}}
.bubble .num{{left:56px;top:170px}}
.bubble h2{{position:absolute;left:230px;right:56px;top:170px;height:200px;display:flex;align-items:center;color:#fff;font-size:88px;line-height:.96}}
.bubble h2 mark{{color:{SKY}}}
.bubble .say{{position:absolute;left:120px;top:var(--say-top,440px);background:#fff;border-radius:40px;padding:30px 44px;font-family:B;font-weight:800;
  font-size:64px;box-shadow:0 10px 30px rgba(0,0,0,.25);transform:rotate(-2deg)}}
.bubble .say:after{{content:"";position:absolute;left:70px;bottom:-34px;border:22px solid transparent;border-top:24px solid #fff;border-left:26px solid #fff}}
.bubble .say small{{display:block;font-family:H;font-weight:700;font-size:40px;color:{TERRA};margin-bottom:2px}}
.bubble .body{{position:absolute;left:56px;right:56px;top:1196px;height:110px;color:#fff;font-size:38px;line-height:1.35}}
/* split */
.split .ph{{position:absolute;left:0;right:0;top:0;height:760px;background-size:cover}}
.split .num{{left:56px;top:800px}}
.split .panel{{position:absolute;left:0;right:0;top:760px;bottom:0;background:{INK};color:#fff}}
.split h2{{position:absolute;left:230px;right:56px;top:60px;height:180px;font-size:76px;line-height:.98;display:flex;align-items:center}}
.split h2 mark{{color:{SKY}}}
.split .body{{position:absolute;left:56px;right:56px;top:270px;height:100px;font-size:36px;line-height:1.35;opacity:.92}}
.split .tip{{position:absolute;left:56px;right:56px;top:400px;height:150px;font-size:54px;line-height:1.05;color:{SKY};transform:rotate(-1.5deg)}}
.split .top{{z-index:2}}
/* summary */
.summary{{background:{TERRA};color:#fff}}
.summary .top{{text-shadow:none}}
.summary .top img{{filter:none}}
.summary h2{{position:absolute;left:56px;right:56px;top:180px;height:220px;font-size:100px;line-height:.95}}
.summary ul{{position:absolute;left:56px;right:56px;top:430px;height:480px;list-style:none}}
.summary li{{font-size:40px;line-height:1.2;padding:14px 0;display:flex;gap:20px;align-items:baseline}}
.summary li b{{font-family:H;font-weight:700;font-size:56px;line-height:.8;color:{INK}}}
.summary .card{{position:absolute;left:56px;right:80px;top:950px;height:250px;background:{PAPER};color:{INK};padding:30px 36px;
  transform:rotate(-1.8deg);box-shadow:0 10px 28px rgba(0,0,0,.25)}}
.summary .card .t{{font-size:56px;line-height:1;margin-bottom:12px}}
.summary .card p{{font-size:32px;line-height:1.35}}
.summary .note{{position:absolute;right:60px;bottom:48px;font-size:46px;color:#fff;transform:rotate(-3deg)}}
"""


def top(dark=False):
    return f'<div class="top{" ink" if dark else ""}"><span>ERASMUS ROMA</span><img src="{LOGO}"></div>'


def bg(s):
    return (f"background-image:url('{(REPO / s['photo']).as_uri()}');"
            f"background-position:{s.get('pos', '50% 50%')}")


def slide_html(s):
    k = s["kind"]
    if k == "cover":
        inner = (f'<div class="bg" style="{bg(s)}"></div><div class="shade"></div>{top()}'
                 f'<div class="sticker">{e(s["sticker"])}</div>'
                 f'<h1 class="t fit">{rich(s["title"])}</h1>'
                 f'<div class="handle">{HANDLE}</div><div class="note hand">{e(s.get("note", "swipe →"))}</div>')
    elif k == "full":
        inner = (f'<div class="bg" style="{bg(s)}"></div><div class="shade"></div>{top()}'
                 f'<div class="num">{s["n"]}</div>'
                 f'<div class="tape"><h2 class="t fit"><span>{rich(s["title"])}</span></h2></div>'
                 f'<div class="line fit">{rich(s["body"])}</div>'
                 + (f'<div class="note hand fit">{e(s["note"])}</div>' if s.get("note") else ""))
    elif k == "polaroid":
        inner = (f'{top(dark=True)}<div class="num">{s["n"]}</div>'
                 f'<h2 class="t fit"><span>{rich(s["title"])}</span></h2>'
                 f'<div class="frame"><div class="ph" style="{bg(s)}"></div><div class="cap hand fit">{e(s["caption"])}</div></div>'
                 f'<div class="small fit">{rich(s.get("small", ""))}</div>')
    elif k == "bubble":
        inner = (f'<div class="bg" style="{bg(s)}"></div><div class="shade"></div>{top()}'
                 f'<div class="num">{s["n"]}</div><h2 class="t fit"><span>{rich(s["title"])}</span></h2>'
                 f'<div class="say" style="--say-top:{s.get("say_top", 440)}px"><small>{e(s.get("say_label", "say this"))}</small>{e(s["say"])}</div>'
                 f'<div class="body fit">{rich(s["body"])}</div>')
    elif k == "split":
        inner = (f'<div class="ph" style="{bg(s)}"></div>{top()}<div class="panel">'
                 f'<h2 class="t fit"><span>{rich(s["title"])}</span></h2>'
                 f'<div class="body fit">{rich(s["body"])}</div>'
                 f'<div class="tip hand fit">{e(s["tip"])}</div></div><div class="num">{s["n"]}</div>')
    elif k == "summary":
        items = "".join(f"<li><b>✓</b><span>{rich(t)}</span></li>" for t in s["items"])
        inner = (f'{top()}<h2 class="t fit">{rich(s["title"])}</h2><ul class="fit">{items}</ul>'
                 f'<div class="card"><div class="t">{rich(s["cta_title"])}</div><p>{rich(s["cta"])}</p></div>'
                 f'<div class="note hand">{e(s.get("note", ""))}</div>')
    else:
        raise SystemExit(f"unknown slide kind: {k}")
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>'
            f'<body class="{k}">{inner}</body></html>')


CHECK = """() => [...document.querySelectorAll('.fit')].filter(el =>
  el.scrollHeight > el.clientHeight + 2 || el.scrollWidth > el.clientWidth + 2).map(el => el.innerText.slice(0, 60))"""


def main():
    deck, out = json.loads(pathlib.Path(sys.argv[1]).read_text()), pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    tmp = out / "_html"
    tmp.mkdir(exist_ok=True)
    errors = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME") or None)
        page = b.new_page(viewport={"width": 1080, "height": 1350})
        for i, s in enumerate(deck["slides"], 1):
            f = tmp / f"slide_{i:02d}.html"
            f.write_text(slide_html(s))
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
    print(f'{len(deck["slides"])} slides -> {out}')


if __name__ == "__main__":
    main()
