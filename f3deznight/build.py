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
    names = list(week["cover_photos"]) + [p["photo"] for p in week.get("album", [])]
    names += [d["photo"] for d in week["days"] if "photo" in d]
    return names + [v["photo"] for d in week["days"] for v in d["venues"] if "photo" in v]


def check_variety(folder, week):
    """The post must not repeat the previous post's style or cover, nor use a photo twice."""
    problems = []
    names = photos_of(week)
    twice = sorted({n for n in names if names.count(n) > 1})
    if week.get("layout") != "spot" and twice:
        problems.append(f"photos used twice: {', '.join(twice)}")
    earlier = sorted(p for p in folder.parent.glob("*/week.json") if p.parent.name < folder.name and (p.parent / "caption.txt").exists())
    if earlier:
        last = json.loads(earlier[-1].read_text())
        if week.get("layout", "pass") == last.get("layout", "pass"):
            problems.append(f"same layout as the previous post ({earlier[-1].parent.name})")
        if set(week["cover_photos"]) & set(last["cover_photos"]):
            problems.append("cover photo already on the previous post's cover")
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
        subprocess.run([sys.executable, str(ROOT / "render_f3dez_night.py"), str(src), tmp], check=True, cwd=ROOT)
        pngs = sorted(pathlib.Path(tmp).glob("slide_*.png"))
        if not 2 <= len(pngs) <= 10:
            sys.exit(f"Instagram carousel needs 2-10 slides, got {len(pngs)}")
        for old in folder.glob("slide_*.jpg"):
            old.unlink()
        for p in pngs:
            Image.open(p).convert("RGB").save(folder / (p.stem + ".jpg"), quality=92)
    tags = {}
    # slide 1 = cover, then the album photos, then one slide per day (spot: one per club)
    groups = [[v] for d in week["days"] for v in d["venues"]] if week.get("layout") == "spot" else [d["venues"] for d in week["days"]]
    first = 2 + (len(week["album"]) if week.get("layout") == "album" else 0)
    for n, venues in enumerate(groups, first):
        hs = []
        for v in venues:
            h = (v.get("ig") or "").strip().lstrip("@").lower()
            if h and h != OWN and h not in hs:
                hs.append(h)
        if hs:
            tags[f"slide_{n:02d}.jpg"] = hs[:20]
    if week.get("daytime"):
        tags[f"slide_{len(week['days']) + 2:02d}.jpg"] = [h.lstrip("@") for h in week.get("daytime_ig", [])]
    (folder / "tags.json").write_text(json.dumps(tags, indent=1))
    print(f"built {len(pngs)} slides in {folder}; tags: {tags}")


if __name__ == "__main__":
    main(sys.argv[1])
