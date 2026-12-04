"""Build a weekly post folder from a week JSON.

Usage:
  python3 build.py posts/2026-12-07/week.json
Reads week.json (same format as templates/week_example.json) and caption.txt from the
same folder, renders the slides with render.py and writes slide_01.jpg ... into that folder.
Pushing the folder to main publishes it to Instagram (see .github/workflows/publish.yml).
"""
import sys, json, pathlib, tempfile, subprocess
from PIL import Image

ROOT = pathlib.Path(__file__).parent.resolve()


def main(week_json):
    src = pathlib.Path(week_json).resolve()
    folder = src.parent
    if not (folder / "caption.txt").exists():
        sys.exit(f"missing {folder}/caption.txt")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, str(ROOT / "render.py"), str(src), tmp], check=True, cwd=ROOT)
        pngs = sorted(pathlib.Path(tmp).glob("slide_*.png"))
        if not 2 <= len(pngs) <= 10:
            sys.exit(f"expected 2-10 slides, got {len(pngs)}")
        for old in folder.glob("slide_*.jpg"):
            old.unlink()
        for p in pngs:
            Image.open(p).convert("RGB").save(folder / (p.stem + ".jpg"), quality=92)
    # organiser tags: slide_02.. = one slide per section, handles from the "ig" field (max 20 per slide)
    week = json.loads(src.read_text())
    tags = {}
    for k, s in enumerate(week["sections"], 2):
        hs = []
        for i in s["items"]:
            h = (i.get("ig") or "").strip().lstrip("@").lower()
            if h and h not in hs:
                hs.append(h)
        if hs:
            tags[f"slide_{k:02d}.jpg"] = hs[:20]
    (folder / "tags.json").write_text(json.dumps(tags, indent=1))
    print("tags:", {k: len(v) for k, v in tags.items()})
    print(f"built {len(pngs)} slides in {folder}")


if __name__ == "__main__":
    main(sys.argv[1])
