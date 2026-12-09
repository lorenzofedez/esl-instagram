"""Erasmus Exchange Rome (@erasmusexchangerome) list carousel.
Usage: python3 render_rome.py post.json out_dir/
Style: warm Roman palette (cream, terracotta, deep red), big condensed title + serif italic accent.
post.json: {"kicker","title","accent","sub","items":[{"tag","date","title","body","tip"}],"cta":{...}}
"""
import json, sys, html, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).parent.resolve()
F = (ROOT / "fonts").as_uri()
e = html.escape
CREAM, TERRA, RED, INK, OCHRE = "#F6FAFD", "#1593D8", "#0B0C10", "#0B0C10", "#4DB7EF"
LOGO = (ROOT / "logo.png").as_uri()

CSS = f"""
@font-face{{font-family:A;src:url('{F}/anton-latin-400-normal.woff2')}}
@font-face{{font-family:P;src:url('{F}/playfair-display-latin-700-italic.woff2');font-style:italic}}
@font-face{{font-family:I;src:url('{F}/inter-latin-500-normal.woff2');font-weight:500}}
@font-face{{font-family:I;src:url('{F}/inter-latin-800-normal.woff2');font-weight:800}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden;font-family:I}}
body{{background:{CREAM};color:{INK};position:relative}}
.frame{{position:absolute;inset:40px;border:3px solid {INK};border-radius:28px}}
.brand{{position:absolute;left:80px;right:80px;bottom:72px;display:flex;justify-content:space-between;font-weight:800;font-size:22px;letter-spacing:.18em;text-transform:uppercase}}
.k{{font-weight:800;font-size:28px;letter-spacing:.3em;text-transform:uppercase;color:{TERRA}}}
.A{{font-family:A;text-transform:uppercase;line-height:.9}}
.P{{font-family:P;font-style:italic}}
.num{{font-family:A;font-size:190px;color:{TERRA};line-height:1}}
.pill{{display:inline-block;background:{INK};color:{CREAM};font-weight:800;font-size:26px;letter-spacing:.12em;padding:14px 26px;border-radius:40px;text-transform:uppercase}}
.tip{{background:{OCHRE};border-radius:22px;padding:32px 38px;font-weight:800;font-size:36px;line-height:1.35}}
.arch{{position:absolute;right:-140px;top:-140px;width:620px;height:620px;border-radius:50%;background:{TERRA};opacity:.14}}
"""


def page(inner, bg=None):
    style = f"background:{bg};" if bg else ""
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body style="{style}">{inner}</body></html>'


def brand(color=INK):
    return f'<div class="brand" style="color:{color};align-items:center"><span style="display:flex;align-items:center;gap:16px"><img src="{LOGO}" style="width:58px">@erasmusexchangerome</span><span>save &amp; share →</span></div>'


def cover(p):
    return page(f"""<img src="{LOGO}" style="position:absolute;right:80px;top:80px;width:230px"><div class="frame"></div>
      <div style="position:absolute;left:90px;right:90px;top:290px">
        <div class="k">{e(p['kicker'])}</div>
        <div class="A" style="font-size:190px;margin-top:40px">{e(p['title'])}</div>
        <div class="P" style="font-size:150px;color:{TERRA};margin-top:6px;line-height:1">{e(p['accent'])}</div>
        <div style="font-weight:800;font-size:40px;margin-top:60px;line-height:1.3;max-width:820px">{e(p['sub'])}</div>
        <div style="margin-top:56px" class="pill">{len(p['items'])} things · free &amp; cheap first</div>
      </div>{brand()}""")


def item(i, n):
    tip = f'<div class="tip" style="margin-top:44px">💡 {e(i["tip"])}</div>' if i.get("tip") else ""
    return page(f"""<div class="frame"></div>
      <div style="position:absolute;left:90px;right:90px;top:110px;bottom:150px;display:flex;flex-direction:column;justify-content:center">
        <div style="display:flex;align-items:flex-end;justify-content:space-between">
          <div class="num">{n:02d}</div><div class="pill" style="background:{TERRA}">{e(i['tag'])}</div></div>
        <div class="k" style="margin-top:30px;color:{INK}">{e(i['date'])}</div>
        <div class="A" style="font-size:150px;margin-top:18px">{e(i['title'])}</div>
        <div style="font-weight:500;font-size:44px;line-height:1.4;margin-top:40px">{i['body']}</div>
        {tip}
      </div>{brand()}""")


def cta(c):
    rows = "".join(f'<div style="display:flex;gap:26px;align-items:flex-start;margin-top:40px"><div class="A" style="font-size:80px;color:{OCHRE};min-width:70px">{k}</div><div><div style="font-weight:800;font-size:42px">{e(a)}</div><div style="font-weight:500;font-size:30px;margin-top:8px;opacity:.85;line-height:1.35">{e(b)}</div></div></div>'
                   for k, (a, b) in enumerate(c["rows"], 1))
    return page(f"""<div class="frame" style="border-color:{CREAM}"></div>
      <div style="position:absolute;left:90px;right:90px;top:140px;color:{CREAM}">
        <div class="k" style="color:{OCHRE}">{e(c['kicker'])}</div>
        <div class="A" style="font-size:150px;margin-top:30px">{e(c['title'])}</div>
        <div class="P" style="font-size:110px;color:{OCHRE};line-height:1">{e(c['accent'])}</div>
        {rows}
        <div class="pill" style="margin-top:60px;background:{CREAM};color:{RED}">link in bio</div>
      </div>{brand(CREAM)}""", RED)


def main(src, out):
    p = json.loads(pathlib.Path(src).read_text())
    out = pathlib.Path(out).resolve(); out.mkdir(parents=True, exist_ok=True)
    slides = [cover(p)] + [item(i, n) for n, i in enumerate(p["items"], 1)] + [cta(p["cta"])]
    if len(slides) > 10:
        sys.exit(f"too many slides ({len(slides)}), Instagram API max is 10")
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for k, h in enumerate(slides, 1):
            f = out / f"slide_{k:02d}.html"; f.write_text(h)
            pg.goto(f.as_uri()); pg.wait_for_timeout(400)
            pg.screenshot(path=str(out / f"slide_{k:02d}.png"))
        b.close()
    print(f"rendered {len(slides)} slides")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
