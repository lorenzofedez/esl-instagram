"""Build an F3DEZ GUESTLIST nightlife post folder (@barcelonanightlife_f3dez).
Usage: python3 f3deznight/build.py f3deznight/posts/2026-12-14/week.json
Needs week.json + caption.txt in the folder; writes slide_XX.jpg and tags.json.
Pushing a new f3deznight/posts/*/caption.txt to main publishes it on @barcelonanightlife_f3dez.
Venue tags: add "ig": "<handle>" to a venue in week.json (only verified handles).
"""
import sys, json, pathlib, tempfile, subprocess
from PIL import Image

from check_prices import check

ROOT = pathlib.Path(__file__).parent.resolve()
OWN = "barcelonanightlife_f3dez"


def photos_of(week):
    crops = [week["cover"]["photo"]] + [a["crop"] for a in week.get("album", [])]
    crops += [d["crop"] for d in week["days"] if "crop" in d]
    crops += [v["crop"] for d in week["days"] for v in d["venues"] if "crop" in v]
    return [c["file"] for c in crops]


def check_variety(folder, week):
    """Same look, different post: new cover photo, title and cover style each time, no photo twice."""
    problems = []
    names = photos_of(week)
    twice = sorted({n for n in names if names.count(n) > 1})
    if twice:
        problems.append(f"photos used twice: {', '.join(twice)}")
    earlier = sorted(p for p in folder.parent.glob("*/week.json") if p.parent.name < folder.name and (p.parent / "caption.txt").exists())
    if earlier:
        last = json.loads(earlier[-1].read_text())
        old = last.get("cover", {})
        old_photos = {old["photo"]["file"]} if old else set(last.get("cover_photos", []))
        title = lambda c: " ".join(ln["text"] for ln in c.get("lines", [])).lower()
        if week["cover"]["photo"]["file"] in old_photos:
            problems.append("cover photo already on the previous post's cover")
        if old and title(week["cover"]) == title(old):
            problems.append("same cover title as the previous post")
        if old and week["cover"]["style"] == old["style"]:
            problems.append("same cover style as the previous post (use low or full, the other one)")
    return problems


def main(week_json):
    src = pathlib.Path(week_json).resolve(); folder = src.parent
    if not ((folder / "caption.txt").exists() or (folder / "caption.ready").exists()):
        sys.exit(f"missing {folder}/caption.txt")
    problems = check(folder)
    if problems:
        sys.exit("prices not verified:\n- " + "\n- ".join(problems))
    week = json.loads(src.read_text())
    problems = check_variety(folder, week)
    if problems:
        sys.exit("too similar to the last post:\n- " + "\n- ".join(problems))
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, str(ROOT / "render_v2.py"), str(src), tmp], check=True, cwd=ROOT)
        pngs = sorted(pathlib.Path(tmp).glob("slide_*.png"))
        if not 2 <= len(pngs) <= 10:
            sys.exit(f"Instagram carousel needs 2-10 slides, got {len(pngs)}")
        for old in folder.glob("slide_*.jpg"):
            old.unlink()
        for p in pngs:
            Image.open(p).convert("RGB").save(folder / (p.stem + ".jpg"), quality=92)
    tags = {}
    # slide 1 = cover, then the album photos, then one slide per club (one day) or per night
    groups = [[v] for d in week["days"] for v in d["venues"]] if len(week["days"]) == 1 else [d["venues"] for d in week["days"]]
    first = 2 + len(week.get("album", []))
    for n, venues in enumerate(groups, first):
        hs = []
        for v in venues:
            h = (v.get("ig") or "").strip().lstrip("@").lower()
            if h and h != OWN and h not in hs:
                hs.append(h)
        if hs:
            tags[f"slide_{n:02d}.jpg"] = hs[:20]
    (folder / "tags.json").write_text(json.dumps(tags, indent=1))
    print(f"built {len(pngs)} slides in {folder}; tags: {tags}")


if __name__ == "__main__":
    main(sys.argv[1])
