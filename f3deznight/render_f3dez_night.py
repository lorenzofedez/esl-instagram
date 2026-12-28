"""F3DEZ GUESTLIST weekly nightlife carousel (@barcelonanightlife_f3dez).
Usage: python3 render_f3dez_night.py week.json out_dir/
Styles, "layout" in week.json: pass (default, ticket), photo (black agenda), paper (off-white agenda),
spot (one club per slide), album (full photos from "album", then the nights). All but pass need "cover_title".
Slides: cover (iridescent, chrome logo) · one slide per day (B/W photo + violet) · guestlist flyer.
"""
import json, sys, html, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).parent.resolve()
e = html.escape
F = (ROOT / "fonts").as_uri()
LOGO = (ROOT / "logo.png").as_uri()
VIOLET, LILAC, DEEP, INK = "#6B3BFF", "#E59BFF", "#3B1C8C", "#0C0B10"

CSS = f"""
@font-face{{font-family:A;src:url('{F}/anton.woff2')}}
@font-face{{font-family:U;src:url('{F}/unbounded-latin-800-normal.woff2');font-weight:800}}
@font-face{{font-family:U;src:url('{F}/unbounded-latin-900-normal.woff2');font-weight:900}}
@font-face{{font-family:I;src:url('{F}/inter-600.woff2');font-weight:600}}
@font-face{{font-family:I;src:url('{F}/inter-800.woff2');font-weight:800}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden;font-family:I}}
.sp{{font-weight:800;letter-spacing:.3em;text-transform:uppercase}}
.chrome{{font-family:A!important;font-weight:400;background:linear-gradient(180deg,#ffffff 0%,#efe4ff 35%,#a98bff 62%,#E59BFF 80%,#ffffff 100%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 3px 0 #3B1C8C) drop-shadow(0 10px 18px #6B3BFF66);letter-spacing:-.02em}}
.grad{{background:linear-gradient(90deg,{VIOLET},{LILAC});-webkit-background-clip:text;background-clip:text;color:transparent}}
/* iridescent paper */
.iri{{background:
  radial-gradient(700px 500px at 15% 10%,#ffffff 0%,transparent 60%),
  radial-gradient(800px 600px at 90% 30%,#d9c9ff 0%,transparent 60%),
  radial-gradient(700px 700px at 10% 90%,#efd6ff 0%,transparent 60%),
  radial-gradient(600px 500px at 85% 95%,#c9d8ff 0%,transparent 60%),#f3eefc;color:{DEEP}}}
.logo{{display:block;margin:0 auto}}
.drk{{background:
  radial-gradient(800px 600px at 10% 0%,#6B3BFF55 0%,transparent 60%),
  radial-gradient(800px 700px at 100% 100%,#E59BFF33 0%,transparent 60%),
  radial-gradient(600px 500px at 90% 10%,#3B1C8C88 0%,transparent 60%),#0C0B10;color:#fff}}
.cv2{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;text-align:center;padding-top:80px}}
.cv2 .k{{font-size:22px;color:{LILAC}}}
.tk{{margin-top:44px;width:780px;border-radius:40px;background:linear-gradient(160deg,#241a45,#120d22);border:2px solid #E59BFF66;box-shadow:0 40px 100px #6B3BFF66;transform:rotate(-4deg);overflow:hidden;text-align:left}}
.tkimg{{height:440px;background-size:cover;background-position:center 30%;position:relative}}
.tkimg::after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 50%,#120d22)}}
.tkimg img{{position:absolute;left:40px;bottom:24px;width:330px;z-index:2;filter:drop-shadow(0 6px 14px #000a)}}
.tkb{{display:flex;justify-content:space-between;align-items:center;padding:30px 50px 26px;color:#fff}}
.tkr{{text-align:right}}
.cv2 .hook{{font-weight:800;font-size:30px;margin-top:64px;color:#ffffffdd;max-width:820px;line-height:1.3}}
.pol{{width:270px;height:340px;background:#fff;padding:12px 12px 50px;box-shadow:0 20px 40px #3B1C8C33}}.pol div{{width:100%;height:100%;background-size:cover;background-position:center}}
.lg{{position:relative;margin-top:40px;transform:perspective(900px) rotateX(8deg)}}
.lg img{{position:relative;z-index:2;filter:drop-shadow(0 6px 4px #3B1C8C55) drop-shadow(0 26px 22px #3B1C8C59) drop-shadow(0 60px 50px #6B3BFF40)}}
.lgsh{{position:absolute;left:12%;right:12%;bottom:-36px;height:46px;border-radius:50%;background:radial-gradient(closest-side,#3B1C8C66,transparent);filter:blur(10px);z-index:1}}
/* cover */
.cv{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;text-align:center;padding-top:110px}}
.cv .k{{font-size:22px;margin-top:34px;color:{LILAC}}}
.cv h1{{font-family:A;font-weight:400;font-size:250px;line-height:.86;margin-top:30px;text-transform:uppercase}}
.cv .dt{{font-family:A;font-size:74px;margin-top:20px;color:#fff;letter-spacing:.02em}}
.cv .hook{{font-weight:800;font-size:30px;margin-top:40px;color:#ffffffdd;max-width:820px;line-height:1.3}}
.pill{{display:inline-block;background:linear-gradient(90deg,{VIOLET},{LILAC});color:#fff;font-weight:800;font-size:22px;letter-spacing:.2em;padding:18px 28px;border-radius:40px;margin-top:46px}}
/* day */
.ph{{position:absolute;inset:0;background-size:cover;background-position:center;filter:grayscale(1) contrast(1.15) brightness(.72)}}
.tint{{position:absolute;inset:0;background:linear-gradient(180deg,{INK}bb 0%,{DEEP}44 45%,{INK}dd 100%)}}
.day{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;text-align:center;color:#fff;padding-top:120px}}
.day h1{{font-family:A;font-weight:400;font-size:210px;line-height:.9;text-transform:uppercase}}
.day .dt{{font-weight:800;font-size:34px;letter-spacing:.32em;margin-top:18px}}
.vs{{margin-top:70px;display:flex;flex-direction:column;gap:38px}}
.v .n{{font-family:A;font-size:84px;line-height:1;text-transform:uppercase}}
.v .i{{font-weight:800;font-size:24px;letter-spacing:.12em;text-transform:uppercase;margin-top:8px;color:{LILAC}}}
.top{{display:inline-block;vertical-align:middle;margin-left:16px;font-family:I;font-weight:800;font-size:16px;letter-spacing:.18em;background:linear-gradient(90deg,{VIOLET},{LILAC});color:#fff;padding:8px 14px;border-radius:20px;transform:translateY(-14px)}}
.dl{{position:absolute;left:0;right:0;bottom:70px;display:flex;flex-direction:column;align-items:center;gap:16px}}
.dl .s{{font-size:16px;color:#ffffffcc}}
/* flyer */
.fl{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;text-align:center;padding:120px 90px 0}}
.fl .y{{font-family:A;font-size:92px;line-height:.95;text-transform:uppercase;color:{DEEP}}}
.fl .b{{font-weight:800;font-size:40px;line-height:1.25;margin-top:50px;color:{DEEP};text-transform:uppercase}}
.fl .m{{font-weight:800;font-size:28px;margin-top:30px;color:{DEEP};text-transform:uppercase}}
.fl .c{{margin-top:56px;background:{DEEP};color:#fff;border-radius:30px;padding:34px 40px;font-weight:800;font-size:30px;line-height:1.35}}
.fl .c span{{color:{LILAC}}}


.pass{{position:absolute;left:64px;right:64px;top:64px;bottom:64px;border-radius:44px;background:linear-gradient(160deg,#1d1538ee,#100c1fee);border:2px solid #E59BFF40;box-shadow:0 30px 90px #6B3BFF55;overflow:hidden;display:flex;flex-direction:column}}
.pass .img{{height:640px;flex-shrink:0;background-size:cover;background-position:center;position:relative}}
.pass .img::after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,#0006 0%,transparent 22%,transparent 50%,#100c1fee 100%)}}
.pass .stk{{position:absolute;left:36px;bottom:24px;z-index:2;width:150px;filter:drop-shadow(0 6px 14px #0006)}}
.pass .no{{position:absolute;right:36px;top:30px;z-index:2;background:#0C0B10bb;color:#E59BFF;border:1px solid #E59BFF66;font-weight:800;font-size:18px;letter-spacing:.2em;padding:10px 16px;border-radius:20px}}
.perf{{height:0;border-top:4px dashed #E59BFF55;margin:0 40px;position:relative}}
.perf::before,.perf::after{{content:"";position:absolute;top:-30px;z-index:3;width:56px;height:56px;border-radius:50%;background:#0C0B10}}
.perf::before{{left:-70px}}.perf::after{{right:-70px}}
.pb{{flex:1;padding:26px 56px 30px;display:flex;flex-direction:column;color:#fff}}
.pb .hd{{display:flex;justify-content:space-between;align-items:baseline}}
.pb h1{{font-size:118px;line-height:.95;text-transform:uppercase;letter-spacing:.005em}}
.pb .dt{{font-weight:800;font-size:24px;letter-spacing:.24em}}
.rows{{margin-top:26px;display:flex;flex-direction:column}}
.r{{display:flex;justify-content:space-between;align-items:center;padding:12px 0;border-bottom:2px solid #E59BFF22}}
.r .n{{font-family:A;font-weight:400;font-size:54px;line-height:1;text-transform:uppercase;letter-spacing:.01em}}
.r .n small{{display:block;font-family:I;font-weight:600;font-size:20px;letter-spacing:.04em;text-transform:none;color:#E59BFF;margin-top:6px}}
.r .t{{text-align:right;font-weight:800;font-size:20px;letter-spacing:.1em;text-transform:uppercase;color:#ffffffcc;white-space:nowrap}}
.r .t b{{display:block;font-family:A;font-weight:400;font-size:46px;letter-spacing:0;color:#E59BFF}}
.r.pick .n::after{{content:"★";font-size:34px;margin-left:12px;vertical-align:top;color:#E59BFF}}
.dk .r{{border-color:#ffffff22}}.dk .r .t{{color:#fff}}.dk .r .n small{{color:#E59BFF}}
.age{{display:inline-block;font-family:I;font-weight:800;font-size:15px;letter-spacing:.12em;border:1.5px solid #E59BFF99;color:#E59BFF;border-radius:14px;padding:3px 9px;margin-left:12px;vertical-align:middle;transform:translateY(-6px)}}
.stk2{{position:absolute;left:34px;top:26px;z-index:2;width:140px;filter:drop-shadow(0 4px 10px #000a)}}
.ov{{position:absolute;left:44px;right:44px;bottom:18px;z-index:2}}
.ovd{{font-weight:800;font-size:22px;letter-spacing:.32em;color:#E59BFF;text-shadow:0 2px 12px #000c}}
.ovh{{font-family:A;font-weight:400;font-size:170px;line-height:.9;text-transform:uppercase;margin-top:4px;color:#fff;letter-spacing:.005em;text-shadow:0 6px 30px #000b}}
.vip{{display:inline-block;font-family:I;font-weight:800;font-size:15px;letter-spacing:.12em;background:#E59BFF;color:#0C0B10;border-radius:14px;padding:4px 10px;margin-left:8px;vertical-align:middle;transform:translateY(-6px)}}
.bar{{margin-top:auto;display:flex;justify-content:space-between;align-items:center;font-weight:800;font-size:16px;letter-spacing:.22em;color:#E59BFF}}
.code{{height:46px;width:300px;background:repeating-linear-gradient(90deg,#E59BFF 0 3px,transparent 3px 6px,#E59BFF 6px 10px,transparent 10px 12px,#E59BFF 12px 13px,transparent 13px 18px)}}
"""


# "theme" in week.json: same PASS slides, another shade of the F3DEZ purple
THEMES = {
    "violet": {},
    "orchid": {"#E59BFF": "#FFB3F1", "#6B3BFF": "#C22BD6", "#3B1C8C": "#7A1590", "#1d1538": "#331038", "#100c1f": "#190a1d"},
    "black": {"#E59BFF": "#F3DCFF", "#6B3BFF": "#9A4FD6", "#3B1C8C": "#5A2A80", "#1d1538": "#1c151c", "#100c1f": "#100b0f"},
}


def themed(doc, theme):
    if 'class="drk"' in doc:
        for a, b in THEMES[theme].items():
            doc = doc.replace(a, b)
    return doc


def page(inner, cls=""):
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{cls}">{inner}</body></html>'


def day_slide(d, n, tot=7):
    rows = "".join(
        f'<div class="r{" pick" if v.get("top") else ""}"><div class="n">{e(v["name"])}<span class="age">{e(v.get("age","18+"))}</span>{"<span class=vip>GIRLS VIP</span>" if v.get("vip") else ""}<small>{e(v.get("party",""))}</small></div>'
        f'<div class="t"><b>{e(v["entry"])}</b>{e(v.get("until",""))}</div></div>' for v in d["venues"])
    photo = (ROOT / "photos" / d["photo"]).as_uri()
    h = {1: 680, 2: 680, 3: 640, 4: 540, 5: 470}.get(len(d["venues"]), 470)
    return page(f"""<div class="pass"><div class="img" style="background-image:url('{photo}');background-position:center {d.get('focus', '50%')};height:{h}px">
      <img class="stk2" src="{LOGO}"><div class="no">PASS {n:02d}/{tot:02d}</div>
      <div class="ov"><div class="ovd">{e(d['date'])}</div><h1 class="ovh">{e(d['day'])}</h1></div></div><div class="perf"></div>
      <div class="pb"><div class="rows" style="margin-top:6px">{rows}</div>
      <div class="bar"><span>PROMOTER &amp; TIMES IN OUR CHANNEL</span><div class="code"></div></div></div></div>""", "drk")


def daytime_slide(items):
    rows = "".join(f'<div class="r"><div class="n">{e(i["name"])}<small>{e(i["sub"])}</small></div>'
                   f'<div class="t"><b>{e(i["when"])}</b>{e(i.get("at",""))}</div></div>' for i in items)
    return page(f"""<div class="pass"><div class="pb" style="color:#fff">
      <div class="dt" style="color:#E59BFF">SPORT &amp; SOCIAL PLANS BY DAY · SAME CREW</div>
      <h1 style="font-family:A;font-weight:400;color:#fff;margin-top:18px;font-size:108px;line-height:.95;text-transform:uppercase">Daytime<br>with F3DEZ</h1>
      <div class="rows dk" style="margin-top:28px">{rows}</div>
      <div class="bar" style="color:#E59BFF;flex-direction:column;align-items:flex-start;gap:10px;margin-top:22px"><span>FOLLOW FOR ALL DAY PLANS</span><span style="font-family:I;font-weight:800;font-size:30px;letter-spacing:.02em;color:#fff;line-height:1.45">@f3dezbarcelona<br>@erasmusexchangebarcelona</span></div></div></div>""", "drk")


# --- photo, paper, spot, album: styles that keep consecutive posts from looking the same ---
PAPER = "#F4F1EA"


def bg(name, focus):
    return f"background:url('{(ROOT / 'photos' / name).as_uri()}') center {focus}/cover no-repeat"


def venue_meta(v):
    return " · ".join(x for x in [v.get("party", ""), v.get("age", "18+"), "girls VIP" if v.get("vip") else ""] if x)


def venue_rows(d, size, fg, sub, line):
    return "".join(
        f'<div style="display:flex;justify-content:space-between;align-items:flex-end;gap:24px;padding:13px 0;border-top:2px solid {line}">'
        f'<div style="min-width:0"><div style="font-family:A;font-size:{size}px;line-height:1.08;color:{fg}">{e(v["name"])}</div>'
        f'<div style="font-weight:600;font-size:23px;color:{sub};margin-top:4px">{e(venue_meta(v))}</div></div>'
        f'<div style="text-align:right;flex-shrink:0;max-width:430px"><div style="font-family:A;font-size:{size - 8}px;line-height:1.08;color:{fg}">{e(v["entry"].capitalize())}</div>'
        f'<div style="font-weight:600;font-size:23px;color:{sub};margin-top:4px">{e(v.get("until", ""))}</div></div></div>' for v in d["venues"])


def photo_cover(w):
    return page(f"""<div style="position:absolute;inset:0;{bg(w['cover_photos'][0], w.get('cover_focus', '10%'))}"></div>
      <div style="position:absolute;inset:0;background:linear-gradient(180deg,#0005 0%,transparent 25%,transparent 45%,#000c 100%)"></div>
      <img src="{LOGO}" style="position:absolute;left:56px;top:56px;width:210px">
      <div style="position:absolute;left:60px;right:60px;bottom:70px;color:#fff">
      <div style="font-family:A;font-size:128px;line-height:1.02">{e(w['cover_title'])}</div>
      <div style="font-weight:600;font-size:36px;margin-top:26px">{e(w.get('cover_sub', w['range_short']))}</div></div>""")


def photo_day(d):
    h = {1: 960, 2: 850, 3: 740, 4: 630}.get(len(d["venues"]), 520)
    return page(f"""<div style="position:absolute;left:0;right:0;top:0;height:{h}px;{bg(d['photo'], d.get('focus', '50%'))}"></div>
      <div style="position:absolute;left:0;right:0;top:{h}px;bottom:0;background:{INK};padding:30px 60px">
      <div style="display:flex;justify-content:space-between;align-items:baseline;color:#fff;margin-bottom:22px">
      <span style="font-family:A;font-size:92px;line-height:1">{e(d['day'])}</span><span style="font-weight:600;font-size:30px;color:{LILAC}">{e(d['date'])}</span></div>
      {venue_rows(d, 48, '#fff', '#ffffffb0', '#ffffff2a')}</div>""")


def paper_cover(w):
    return page(f"""<div style="position:absolute;inset:0;background:{PAPER};color:{INK};padding:60px;display:flex;flex-direction:column">
      <div style="font-family:A;font-size:136px;line-height:1.02">{e(w['cover_title'])}</div>
      <div style="font-weight:600;font-size:34px;margin-top:22px">{e(w.get('cover_sub', w['range_short']))}</div>
      <div style="flex:1;margin-top:40px;{bg(w['cover_photos'][0], w.get('cover_focus', '50%'))}"></div>
      <img src="{LOGO}" style="position:absolute;right:84px;bottom:84px;width:200px"></div>""")


def paper_day(d):
    return page(f"""<div style="position:absolute;inset:0;background:{PAPER};color:{INK};padding:60px">
      <div style="display:flex;justify-content:space-between;height:{640 if len(d['venues']) < 5 else 520}px">
      <div style="width:470px"><div style="font-family:A;font-size:{100 if len(d['day']) > 8 else 112}px;line-height:1">{e(d['day'])}</div>
      <div style="font-weight:800;font-size:30px;margin-top:16px;color:{VIOLET}">{e(d['date'])}</div>
      <div style="font-weight:600;font-size:32px;line-height:1.4;margin-top:28px;padding-right:20px">{e(d.get('note', ''))}</div></div>
      <div style="width:450px;height:100%;{bg(d['photo'], d.get('focus', '30%'))}"></div></div>
      <div style="margin-top:36px">{venue_rows(d, 52, INK, '#0C0B10b0', '#0C0B1030')}</div></div>""")


def spot_cover(w):
    """Lilac block with a very big headline, photo strip below."""
    strip = "".join(f'<div style="flex:1;{bg(n, "35%")}"></div>' for n in w["cover_photos"][:3])
    return page(f"""<div style="position:absolute;inset:0;background:{LILAC};color:{INK};display:flex;flex-direction:column">
      <div style="padding:56px 60px 44px"><img src="{LOGO}" style="width:190px;display:block;margin-bottom:34px">
      <div style="font-family:A;font-size:158px;line-height:1">{e(w['cover_title'])}</div>
      <div style="font-weight:800;font-size:34px;margin-top:24px">{e(w.get('cover_sub', w['range_short']))}</div></div>
      <div style="flex:1;display:flex">{strip}</div></div>""")


def spot_venue(d, v):
    """One club: photo on top, club name, price on a lilac band."""
    return page(f"""<div style="position:absolute;inset:0;background:{INK};color:#fff">
      <div style="position:absolute;left:0;right:0;top:0;height:760px;{bg(v['photo'], v.get('focus', '35%'))}"></div>
      <div style="position:absolute;left:0;top:0;background:{LILAC};color:{INK};font-weight:800;font-size:34px;padding:22px 34px">{e(d['day'])} {e(d['date'])}</div>
      <div style="position:absolute;left:60px;right:60px;top:800px">
      <div style="font-family:A;font-size:150px;line-height:1">{e(v['name'])}</div>
      <div style="font-weight:600;font-size:36px;margin-top:14px;color:#ffffffc0">{e(venue_meta(v))}</div></div>
      <div style="position:absolute;left:0;right:0;bottom:0;background:{LILAC};color:{INK};padding:26px 60px 32px;display:flex;justify-content:space-between;align-items:center;gap:30px">
      <span style="font-family:A;font-size:100px;line-height:1.05">{e(v['entry'].capitalize())}</span>
      <span style="font-weight:800;font-size:36px;text-align:right">{e(v.get('until', ''))}</span></div></div>""")


def album_photo(p):
    """One real photo, nothing over it but a short line if there is one."""
    line = (f'<div style="position:absolute;left:0;bottom:70px;background:{PAPER};color:{INK};font-weight:800;font-size:36px;padding:20px 34px">{e(p["text"])}</div>'
            if p.get("text") else "")
    return page(f"""<div style="position:absolute;inset:0;{bg(p['photo'], p.get('focus', '10%'))}"></div>{line}""")


def tickets_slide(w):
    """Last slide for a night with no free entry ("last_slide": "tickets"): the flyer would be wrong at the door."""
    rows = "".join(f'<div class="r"><div class="n" style="font-size:64px;color:#E59BFF;min-width:120px">{i:02d}</div>'
                   f'<div class="n" style="flex:1;padding-left:10px">{e(t)}</div></div>' for i, t in enumerate(w["ticket_steps"], 1))
    return page(f"""<div class="pass"><div class="pb">
      <h1 style="font-family:A;font-weight:400;margin-top:20px;font-size:150px">{e(w['ticket_title'])}</h1>
      <div class="rows dk" style="margin-top:40px">{rows}</div>
      <p style="font-weight:600;font-size:28px;line-height:1.4;margin-top:40px">{e(w['ticket_note'])}</p>
      <div class="bar"><span>TICKETS · LINK IN BIO</span><img src="{LOGO}" style="width:200px"></div></div></div>""", "drk")


def styled_slides(w):
    """Cover and content slides of the chosen style, or None for the pass style."""
    layout = w.get("layout", "pass")
    if layout == "photo":
        return [photo_cover(w)] + [photo_day(d) for d in w["days"]]
    if layout == "paper":
        return [paper_cover(w)] + [paper_day(d) for d in w["days"]]
    if layout == "spot":
        return [spot_cover(w)] + [spot_venue(d, v) for d in w["days"] for v in d["venues"]]
    if layout == "album":
        return [photo_cover(w)] + [album_photo(p) for p in w["album"]] + [photo_day(d) for d in w["days"]]
    if layout != "pass":
        sys.exit(f"unknown layout: {layout}")
    return None


def main(src, out):
    w = json.loads(pathlib.Path(src).read_text())
    out = pathlib.Path(out).resolve(); out.mkdir(parents=True, exist_ok=True)
    pols = "".join(
        f'<div class="pol" style="transform:{t}"><div style="background-image:url(\'{(ROOT / "photos" / n).as_uri()}\')"></div></div>'
        for n, t in zip(w.get("cover_photos", []), ["rotate(-6deg)", "translateY(-20px)", "rotate(6deg)"]))
    dark = w.get("cover_style") == "dark" or w.get("cover", {}).get("style") == "polaroid-dark"
    nd = len(w["days"])
    kick = w.get("cover_kicker", "this week's guestlist")
    foot = w.get("cover_footer", f"free entry · {nd} nights · best clubs in bcn →")
    txt, pillbg, pillfg = (LILAC, LILAC, INK) if dark else (DEEP, DEEP, "#fff")
    glow = "filter:drop-shadow(0 0 40px #6B3BFF99) drop-shadow(0 0 90px #E59BFF33)" if dark else ""
    slides = [page(f"""<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;padding-top:110px;text-align:center;color:{txt}">
        <div class="sp" style="font-size:24px">{e(kick)}</div>
        <img src="{LOGO}" style="width:880px;margin-top:40px;{glow}">
        <div style="margin-top:40px;background:{pillbg};color:{pillfg};border-radius:60px;padding:22px 44px;font-family:U;font-weight:800;font-size:40px">{e(w['range_short'])}</div>
        <div style="display:flex;gap:28px;margin-top:80px">{pols}</div>
        <div class="sp" style="font-size:22px;margin-top:70px">{e(foot)}</div></div>""", "drk" if dark else "iri")]
    styled = styled_slides(w)
    if styled:
        slides = styled
    else:
        slides += [album_photo(p) for p in w.get("photo_slides", [])]
        slides += [day_slide(d, i, nd) for i, d in enumerate(w["days"], 1)]
    if w.get("daytime"):
        slides.append(daytime_slide(w["daytime"]))
    steps = [("01", "Join our channel", "F3DEZ GUESTLIST · tap our profile, it's right under the bio"),
             ("02", "Find tonight's promoter", "Every day we post the promoter of each club, with photo and free-entry time"),
             ("03", "At the door", "Show the F3DEZ flyer (last slide) and arrive before the free-entry time")]
    st = "".join(f'<div class="r"><div class="n" style="font-size:64px;color:#E59BFF;min-width:120px">{a}</div><div style="flex:1;padding-left:10px"><div class="n">{e(b)}</div><small style="display:block;font-weight:600;font-size:24px;color:#ffffffcc;margin-top:8px;line-height:1.35">{e(c)}</small></div></div>' for a, b, c in steps)
    howto = page(f"""<div class="pass"><div class="pb" style="color:#fff">
      <div class="dt" style="color:#E59BFF;margin-top:20px">FREE ENTRY IN 3 STEPS</div>
      <h1 style="font-family:A;font-weight:400;color:#fff;margin-top:14px;font-size:150px;line-height:.95;text-transform:uppercase">How to<br>get in</h1>
      <div class="rows dk" style="margin-top:40px">{st}</div>
      <div class="bar" style="color:#E59BFF"><span>ALL INFO IN THE CHANNEL · LINK IN BIO</span><img src="{LOGO}" style="width:200px"></div></div></div>""", "drk")
    # Instagram API carousels max 10 slides: if the separate how-to slide doesn't fit, its 3 steps go on the flyer.
    merged = bool(styled) or len(slides) + 2 > 10 or w.get("last_slide") == "tickets"
    if not merged:
        slides.append(howto)
    mini = "".join(f'<div style="display:flex;gap:22px;align-items:baseline;text-align:left"><span style="font-family:A;font-size:44px;color:{VIOLET};min-width:60px">{a}</span><span style="font-weight:800;font-size:26px;line-height:1.3;text-transform:uppercase">{e(b)}<br><span style="font-weight:600;text-transform:none;font-size:22px;color:{DEEP}cc">{e(c)}</span></span></div>' for a, b, c in steps[:2] + [("03", "At the door", "Show this screenshot and arrive before the free-entry time")])
    if w.get("last_slide") == "tickets":
        slides.append(tickets_slide(w))
    elif merged:
        slides.append(page(f"""<div class="fl" style="padding-top:130px"><div class="y">You are on the</div>
        <img class="logo" src="{LOGO}" style="width:700px;margin-top:16px">
        <div class="b" style="margin-top:34px;font-size:36px">Show this screenshot at the door and say “I'm on F3DEZ guestlist”</div>
        <div style="margin-top:40px;display:flex;flex-direction:column;gap:20px;color:{DEEP};width:860px">{mini}</div>
        <div class="c" style="margin-top:40px;padding:26px 40px;font-size:28px">Every night, new free entries →<br><span>Join our channel F3DEZ GUESTLIST</span> · link in bio</div></div>""", "iri"))
    else:
        slides.append(page(f"""<div class="fl"><div class="y">You are on the</div>
        <img class="logo" src="{LOGO}" style="width:780px;margin-top:20px">
        <div class="b">Just show this screenshot at the door and say “I'm on F3DEZ guestlist”</div>
        <div class="m">Valid for you and your friends</div>
        <div class="c">Every night, new free entries →<br><span>Join our channel F3DEZ GUESTLIST</span><br>link in bio</div></div>""", "iri"))
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for k, h in enumerate(slides, 1):
            f = out / f"slide_{k:02d}.html"; f.write_text(themed(h, w.get("theme", "violet")))
            pg.goto(f.as_uri()); pg.wait_for_timeout(500)
            pg.screenshot(path=str(out / f"slide_{k:02d}.png"))
        b.close()
    print(f"rendered {len(slides)} slides")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
