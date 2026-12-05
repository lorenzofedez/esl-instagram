"""Build an F3DEZ weekly sport post folder.
Usage: python3 f3dez/build.py f3dez/posts/2026-12-07/week.json
Needs week.json + caption.txt in the folder; writes slide_XX.jpg and tags.json.
Pushing a new f3dez/posts/*/caption.txt to main publishes it on @f3dezbarcelona.
"""
import sys, json, pathlib, tempfile, subprocess
from PIL import Image

ROOT = pathlib.Path(__file__).parent.resolve()


def main(week_json):
    src = pathlib.Path(week_json).resolve(); folder = src.parent
    if not (folder / "caption.txt").exists():
        sys.exit(f"missing {folder}/caption.txt")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, str(ROOT / "render_f3dez.py"), str(src), tmp], check=True, cwd=ROOT)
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
            if h and h not in out and h != "f3dezbarcelona":  # don't tag ourselves
                out.append(h)
        return out[:20]
    tags = {}
    if week.get("others") and handles(week["others"]):
        tags["slide_03.jpg"] = handles(week["others"])
    (folder / "tags.json").write_text(json.dumps(tags, indent=1))
    print(f"built {len(pngs)} slides in {folder}; tags: {tags}")


if __name__ == "__main__":
    main(sys.argv[1])
