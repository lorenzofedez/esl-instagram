"""ESL carousel system ("the ESL line"): deck JSON -> Instagram slides + an editable PowerPoint/Canva file.

Usage:
  python3 carousels/render.py carousels/decks/<name>.json <out folder>          # slide_01.jpg ...
  python3 carousels/render.py --pptx out.pptx deck1.json deck2.json ...         # editable version
Three templates: cover, stop (one numbered point) and summary. See carousels/README.md.
"""
import html, json, pathlib, re, sys, tempfile
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).parent.parent.resolve()
INK, PAPER, YELLOW = "#14120F", "#F7F3EA", "#FFD84D"
# One palette for the whole brand. A line only changes the topic label. The keys are used in the deck JSON ("line").
LINES = {
    "arrive": (YELLOW, "moving to bcn"),
    "life": (YELLOW, "student life"),
    "together": (YELLOW, "do it together"),
}
STOP_X = [130, 335, 540, 745, 950]
F = "file:///usr/share/fonts/opentype/inter/InterDisplay-"
CSS = "".join(f"@font-face{{font-family:ID;src:url('{F}{n}.otf');font-weight:{w}}}"
              for n, w in (("Black", 900), ("Bold", 700), ("Medium", 500))) + f"""
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;overflow:hidden;position:relative;font-family:ID;color:{INK};background:var(--bg)}}
.a{{position:absolute}} .ph{{position:absolute;object-fit:cover}}
.rail{{position:absolute;height:18px;background:{INK}}}
.dot{{position:absolute;border-radius:50%;border:10px solid {INK};background:#fff;width:46px;height:46px}}
.dot.done{{background:var(--c)}}
.num{{position:absolute;width:170px;height:170px;border-radius:50%;background:{INK};border:12px solid var(--bg);color:var(--c);
 font-weight:900;font-size:106px;letter-spacing:-.05em;line-height:146px;text-align:center}}
.h{{font-weight:900;letter-spacing:-.045em;word-spacing:.13em;line-height:.96}}
.b{{font-weight:500;font-size:42px;line-height:1.24;letter-spacing:-.01em}}
.tip{{position:absolute;left:70px;right:70px;bottom:94px;background:{INK};border-radius:30px;padding:20px 36px 26px}}
.tl{{font-weight:700;font-size:30px;color:var(--c);margin-bottom:4px}}
.tt{{font-weight:700;font-size:43px;line-height:1.14;letter-spacing:-.025em;color:#fff}}
.foot{{position:absolute;bottom:36px;font-weight:700;font-size:25px}}
.pill{{position:absolute;background:var(--c);border-radius:99px;font-weight:700;font-size:30px;padding:14px 28px}}
.hl{{background:var(--c);color:{INK};display:table;padding:4px 22px 18px;margin-left:-6px;border-radius:14px}}
.bub{{position:absolute;border-radius:34px;padding:22px 32px;font-weight:500;font-size:36px;line-height:1.2;background:#fff}}
"""
PHOTO = 720  # height of the picture on the numbered slides
e = html.escape


def img(src, x, y, w, h, pos="50% 50%"):
    return (f'<img class="ph" data-x="img" src="{(ROOT / src).as_uri()}" '
            f'style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;object-position:{pos}">')


def txt(cls, t, style="", tag="div"):
    return f'<{tag} class="{cls}" data-x="text" style="{style}">{e(t).replace(chr(10), "<br>")}</{tag}>'


def box(cls, style="", inner=""):
    return f'<div class="{cls}" data-x="box" style="{style}">{inner}</div>'


def visual(v, c):
    """Drawn pictures for facts. Never use these for people or activities: those need our own photos."""
    out = box("a", f"left:0;top:0;width:1080px;height:{PHOTO}px;background:{INK}")
    if "photo" in v:  # a dark photo behind the fact
        out += img(v["photo"], 0, 0, 1080, PHOTO, v.get("pos", "50% 50%"))
    if v["kind"] == "chat":
        y = 80
        for who, t, w in v["messages"]:
            side = "right:70px" if who == "me" else "left:70px"
            n = t.count("\n") + 1
            out += txt("bub", t, f"{side};top:{y}px;width:{w}px;" + (f"background:{c}" if who == "me" else ""))
            y += 44 + 43 * n + 22
    elif v["kind"] == "price":
        out += txt("a h", v["big"], f"left:66px;top:125px;font-size:230px;color:{c}")
        out += txt("a tt", v["label"], "left:76px;top:365px;font-size:44px")
        out += txt("a b", v["note"], "left:76px;top:445px;color:#fff;font-size:36px;width:900px")
    elif v["kind"] == "cards":
        for k, (t, b) in enumerate(v["cards"]):
            x = 70 + k * 482
            out += box("a", f"left:{x}px;top:95px;width:458px;height:440px;border-radius:34px;background:{c if k else '#fff'}")
            out += txt("a h", t, f"left:{x + 34}px;top:129px;width:400px;font-size:58px;line-height:1")
            out += txt("a b", b, f"left:{x + 34}px;top:267px;width:400px;font-size:34px")
    elif v["kind"] == "list":
        out += box("a", "left:150px;top:80px;width:780px;height:470px;border-radius:34px;background:#fff")
        out += txt("a h", v["title"], "left:200px;top:117px;font-size:54px")
        for k, (done, t) in enumerate(v["items"]):
            y = 213 + k * 78
            out += box("a", f"left:200px;top:{y}px;width:44px;height:44px;border:5px solid {INK};border-radius:10px;"
                            f"background:{c if done else '#fff'}")
            out += txt("a b", t, f"left:270px;top:{y - 3}px;width:640px;font-size:38px")
    return out


def cover(d):
    s = d["cover"]
    c, label = LINES[d["line"]]
    size = s.get("size", 128)
    # "up" moves the photo up (px) so that faces sit above the title
    h = box("a", f"left:0;top:0;width:1080px;height:1350px;background:{INK}")
    h += img(s["photo"], 0, -s.get("up", 0), 1080, 1350, s.get("pos", "50% 50%"))
    h += ('<div class="a" data-x="shade" style="left:0;top:0;width:1080px;height:1350px;background:'
          'linear-gradient(180deg,rgba(0,0,0,.42),rgba(0,0,0,0) 22%,rgba(0,0,0,.05) 40%,rgba(0,0,0,.86) 78%,rgba(0,0,0,.92))"></div>')
    h += txt("pill", label, "left:70px;top:70px")
    h += img("carousels/brand/logo-white.png", 690, 52, 320, 114)
    h += '<div class="a" style="left:70px;right:50px;bottom:250px;color:#fff">'
    h += txt("h", s["title"], f"font-size:{size}px;margin-bottom:14px")
    h += txt("h hl", s["highlight"], f"font-size:{size}px")
    h += txt("b", s["sub"], "margin-top:26px;font-size:38px;color:#fff") + "</div>"
    # the line starts here and leaves the slide on the right: the next slide continues it
    h += box("rail", f"left:100px;top:1197px;width:980px;background:{c}")
    h += box("dot", f"left:70px;top:1176px;width:60px;height:60px;border-color:{c};background:{INK}")
    h += txt("foot", "@exchangestudentlife_bcn", "left:70px;color:#fff")
    h += txt("foot", "swipe →", "right:70px;color:#fff")
    return h


def stop(d, k):
    s = d["stops"][k]
    c, label = LINES[d["line"]]
    if "visual" in s:
        h = visual(s["visual"], c)
    else:
        h = img(s["photo"], 0, 0, 1080, PHOTO, s.get("pos", "50% 40%"))
    n = len(d["stops"])
    h += box("rail", f"left:0;top:{PHOTO - 9}px;width:1080px")
    for j in range(n):
        if j != k:
            h += box("dot" + (" done" if j < k else ""), f"left:{STOP_X[j] - 23}px;top:{PHOTO - 23}px")
    h += txt("num", str(k + 1), f"left:{STOP_X[k] - 85}px;top:{PHOTO - 85}px")
    if s.get("when"):
        h += txt("pill", s["when"], "left:70px;top:60px;font-size:36px")
    h += f'<div class="a" style="left:70px;right:50px;top:{PHOTO + 102}px">'
    h += txt("h", s["title"], f"font-size:{s.get('size', 84)}px;margin-bottom:14px")
    h += txt("b", s["body"]) + "</div>"
    h += box("tip", "", txt("tl", s.get("tip_label", "tip")) + txt("tt", s["tip"]))
    h += txt("foot", "@exchangestudentlife_bcn", "left:70px") + txt("foot", label, "right:70px")
    return h


def summary(d):
    s = d["summary"]
    c, label = LINES[d["line"]]
    n = len(d["stops"])
    h = txt("a h", s["title"], f"left:70px;top:76px;width:940px;font-size:{s.get('size', 104)}px")
    top, step = 372, 124
    h += box("rail", f"left:0;top:{top - 9}px;width:122px")
    h += box("rail", f"left:104px;top:{top - 9}px;width:18px;height:{step * n + 20}px")
    for k, st in enumerate(d["stops"]):
        y = top + k * step
        h += txt("num", str(k + 1), f"left:68px;top:{y - 45}px;width:90px;height:90px;border-width:0;font-size:52px;line-height:88px")
        h += txt("a h", st.get("short", st["title"]).replace("\n", " "),
                 f"left:190px;top:{y - 27}px;width:850px;font-size:50px;letter-spacing:-.035em")
    h += box("a", f"left:70px;top:{top + step * n - 14}px;width:940px;height:228px;border-radius:34px;background:{INK}")
    h += txt("a h", s["cta"], f"left:112px;top:{top + step * n + 20}px;width:860px;font-size:62px;color:{c}")
    h += txt("a b", s["cta_small"], f"left:112px;top:{top + step * n + 154}px;width:860px;font-size:32px;color:#fff")
    h += txt("foot", "@exchangestudentlife_bcn", "left:70px")
    h += img("carousels/brand/logo-ink.png", 730, 1218, 280, 99)
    return h


def pages(path):
    d = json.loads(pathlib.Path(path).read_text())
    c = LINES[d["line"]][0]
    bodies = [cover(d)] + [stop(d, k) for k in range(len(d["stops"]))] + [summary(d)]
    # calm paper for the information, full yellow only on the last slide
    grounds = [INK] + [PAPER] * len(d["stops"]) + [c]
    return [f'<!doctype html><meta charset="utf-8"><style>:root{{--c:{c};--bg:{g}}}{CSS}</style><body>{b}</body>'
            for b, g in zip(bodies, grounds)]


MEASURE = """() => [...document.querySelectorAll('[data-x]')].map(n => {
  const r = n.getBoundingClientRect(), s = getComputedStyle(n), p = v => parseFloat(v) || 0;
  return {k: n.dataset.x, x: r.x, y: r.y, w: r.width, h: r.height, src: n.src || '', pos: s.objectPosition,
    nw: n.naturalWidth || 0, nh: n.naturalHeight || 0, text: n.innerText || '', color: s.color, bg: s.backgroundColor,
    size: p(s.fontSize), weight: +s.fontWeight, lh: p(s.lineHeight), align: s.textAlign, radius: p(s.borderTopLeftRadius),
    pct: s.borderTopLeftRadius.includes('%'), bw: p(s.borderTopWidth), bc: s.borderTopColor, pl: p(s.paddingLeft),
    pt: p(s.paddingTop), over: n.scrollWidth > n.clientWidth + 1}})"""


def browse(docs, each):
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for k, doc in enumerate(docs, 1):
            f = pathlib.Path(tmp) / f"{k}.html"
            f.write_text(doc)
            pg.goto(f.as_uri())
            pg.evaluate("document.fonts.ready")
            each(k, pg)
        b.close()


def check(k, items):
    """Stop on text that leaves the slide or runs into the tip box."""
    tip = next((i for i in items if i["k"] == "box" and i["radius"] == 30), None)
    for i in items:
        if i["k"] != "text" or i["pct"]:
            continue
        if i["x"] + i["w"] > 1080 or i["y"] + i["h"] > 1340 or i["over"]:
            sys.exit(f"slide {k}: text does not fit: {i['text']!r}")
        if tip and i["y"] < tip["y"] and i["y"] + i["h"] > tip["y"] - 12:
            sys.exit(f"slide {k}: too much text above the tip: {i['text']!r}")


def to_jpg(deck, out):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("slide_*.jpg"):
        old.unlink()

    def shot(k, pg):
        check(k, pg.evaluate(MEASURE))
        pg.screenshot(path=str(out / f"slide_{k:02d}.jpg"), type="jpeg", quality=93)
    browse(pages(deck), shot)
    print(f"{len(list(out.glob('slide_*.jpg')))} slides in {out}")


def to_pptx(target, decks):
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.util import Emu, Pt
    px = lambda v: Emu(int(v * 9525))
    rgb = lambda s: [float(x) for x in re.findall(r"[\d.]+", s)]
    prs = Presentation()
    prs.slide_width, prs.slide_height = px(1080), px(1350)

    def shape(sl, i, fill):
        kind = MSO_SHAPE.OVAL if i["pct"] else MSO_SHAPE.ROUNDED_RECTANGLE if i["radius"] else MSO_SHAPE.RECTANGLE
        b = i["bw"] / 2  # PowerPoint draws borders centred on the edge
        s = sl.shapes.add_shape(kind, px(i["x"] + b), px(i["y"] + b), px(i["w"] - 2 * b), px(i["h"] - 2 * b))
        if kind == MSO_SHAPE.ROUNDED_RECTANGLE:
            s.adjustments[0] = min(.5, i["radius"] / min(i["w"], i["h"]))
        s.fill.solid()
        s.fill.fore_color.rgb = RGBColor(*map(int, fill[:3]))
        if i["bw"]:
            s.line.color.rgb = RGBColor(*map(int, rgb(i["bc"])[:3]))
            s.line.width = Pt(i["bw"] * .75)
        else:
            s.line.fill.background()
        s.shadow.inherit = False

    def add(k, pg):
        sl = prs.slides.add_slide(prs.slide_layouts[6])
        sl.background.fill.solid()
        sl.background.fill.fore_color.rgb = RGBColor(*map(int, rgb(pg.evaluate("getComputedStyle(document.body).backgroundColor"))[:3]))
        for i in pg.evaluate(MEASURE):
            if i["k"] == "img":
                pic = sl.shapes.add_picture(i["src"][7:], px(i["x"]), px(i["y"]), px(i["w"]), px(i["h"]))
                fx, fy = [float(v.strip("%")) / 100 for v in i["pos"].split()]
                sc = max(i["w"] / i["nw"], i["h"] / i["nh"])
                cx, cy = 1 - i["w"] / (i["nw"] * sc), 1 - i["h"] / (i["nh"] * sc)
                pic.crop_left, pic.crop_right, pic.crop_top, pic.crop_bottom = cx * fx, cx * (1 - fx), cy * fy, cy * (1 - fy)
                continue
            if i["k"] == "shade":
                s = sl.shapes.add_picture(str(SHADE), 0, 0, px(1080), px(1350))
                continue
            bg = rgb(i["bg"])
            if len(bg) == 3 or bg[3] > 0:
                shape(sl, i, bg)
            if i["k"] != "text":
                continue
            left = i["x"] + i["pl"] + i["bw"]
            slack = 0 if i["align"] == "center" else 40
            tb = sl.shapes.add_textbox(px(left), px(i["y"] + i["pt"] + i["bw"]), px(i["w"] - 2 * (i["pl"] + i["bw"]) + slack),
                                       px(i["h"] - 2 * i["pt"]))
            tf = tb.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
            tf.vertical_anchor = MSO_ANCHOR.TOP
            for n, line in enumerate(i["text"].split("\n")):
                para = tf.paragraphs[0] if n == 0 else tf.add_paragraph()
                para.line_spacing = Pt((i["lh"] or i["size"] * 1.2) * .75)
                para.alignment = PP_ALIGN.CENTER if i["align"] == "center" else PP_ALIGN.LEFT
                r = para.add_run()
                r.text = line
                r.font.name, r.font.size, r.font.bold = "Inter", Pt(round(i["size"] * .75 * (.94 if i["weight"] == 900 else .93), 1)), i["weight"] >= 700
                r.font.color.rgb = RGBColor(*map(int, rgb(i["color"])[:3]))
                if i["weight"] == 900:
                    r._r.get_or_add_rPr().set("spc", str(int(-i["size"] * .75 * 4)))

    from PIL import Image
    SHADE = pathlib.Path(tempfile.mkdtemp()) / "shade.png"
    ramp = Image.new("RGBA", (1, 1350))
    pts = [(0, .42), (.22, 0), (.40, .05), (.78, .86), (1, .92)]
    for y in range(1350):
        t = y / 1349
        (a, av), (b, bv) = next(p for p in zip(pts, pts[1:]) if t <= p[1][0])
        ramp.putpixel((0, y), (0, 0, 0, int(255 * (av + (bv - av) * (t - a) / (b - a)))))
    ramp.resize((8, 1350)).save(SHADE)
    browse([p for d in decks for p in pages(d)], add)
    prs.save(target)
    print(f"{len(prs.slides)} editable slides in {target}")


if __name__ == "__main__":
    if sys.argv[1] == "--pptx":
        to_pptx(sys.argv[2], sys.argv[3:])
    else:
        to_jpg(sys.argv[1], sys.argv[2])
