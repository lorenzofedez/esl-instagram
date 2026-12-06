"""Build an Mamma Mia BCN weekly post folder.
Usage: python3 mammamia/build.py mammamia/posts/2026-12-07/week.json
Needs week.json + caption.txt in the folder; writes slide_XX.jpg and tags.json.
Pushing a new mammamia/posts/*/caption.txt to main publishes it on @mammamiasbcn.
"""
import sys, json, pathlib, tempfile, subprocess
from PIL import Image

ROOT = pathlib.Path(__file__).parent.resolve()


def main(week_json):
    src = pathlib.Path(week_json).resolve(); folder = src.parent
    if not (folder / "caption.txt").exists():
        sys.exit(f"missing {folder}/caption.txt")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, str(ROOT / "render_mammamia.py"), str(src), tmp], check=True, cwd=ROOT)
        pngs = sorted(pathlib.Path(tmp).glob("slide_*.png"))
        for old in folder.glob("slide_*.jpg"):
            old.unlink()
        for p in pngs:
            Image.open(p).convert("RGB").save(folder / (p.stem + ".jpg"), quality=92)
    week = json.loads(src.read_text())

    def handles(items):
        out = []
        for i in items:
            h = (i.get("ig") or "").strip().lstrip("@").lower()
            if h and h not in out and h != "mammamiasbcn":  # don't tag ourselves
                out.append(h)
        return out[:20]
    tags = {}
    ev = week.get("events", [])
    for slide, courses in (("slide_02.jpg", ("antipasti", "primi")), ("slide_03.jpg", ("secondi", "dolci"))):
        hs = handles([i for i in ev if i.get("course") in courses])
        if hs:
            tags[slide] = hs
    fs = handles(week.get("food", []))
    if fs:
        tags["slide_04.jpg"] = fs
    (folder / "tags.json").write_text(json.dumps(tags, indent=1))
    print(f"built {len(pngs)} slides in {folder}; tags: {tags}")


if __name__ == "__main__":
    main(sys.argv[1])
