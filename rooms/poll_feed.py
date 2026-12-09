"""Read approved rooms (Stato=Approvata, OK social=Sì, not yet on IG) from the Housing panel web app
and create rooms/<id>/room.json for each one not already in the repo. Prints the new folders."""
import json, os, pathlib, re, urllib.request
FEED = os.environ["ROOMS_FEED_URL"]
HANDLES = {"barcelona": "barcelonarentroom", "girona": "erasmus_girona", "tarragona": "erasmus_tarragona", "rome": "erasmusexchangerome"}
def first(s): return re.split(r"\s/\s|\(", str(s or ""))[0].strip()
with urllib.request.urlopen(f"{FEED}?action=rooms_feed", timeout=60) as r:
    rooms = json.load(r).get("rooms", [])
print(f"feed: {len(rooms)} approved room(s) waiting", flush=True)
new = []
for x in rooms:
    rid = re.sub(r"[^A-Za-z0-9_-]", "", str(x.get("id", "")))
    city = str(x.get("city", "")).strip()
    if not rid or city.lower() not in HANDLES: continue
    d = pathlib.Path("rooms") / rid
    if (d / "room.json").exists(): continue
    t = str(x.get("type", "")).lower(); b = str(x.get("bills", "")).lower()
    room = {"id": rid, "city": city, "area": str(x.get("area", "")).strip(),
            "type": "apartment" if "apartment" in t else "residence" if "residence" in t else "room",
            "rent": x.get("rent"), "bills": "included" if "included" in b else "fixed" if "fixed" in b else "variable",
            "bills_amount": x.get("bills_amount"), "available_from": x.get("available_from"),
            "min_stay": "" if "no minimum" in str(x.get("min_stay", "")).lower() else first(x.get("min_stay")),
            "handle": HANDLES[city.lower()], "photo_url": x.get("photo_url")}
    d.mkdir(parents=True, exist_ok=True); (d / "room.json").write_text(json.dumps(room, indent=1, ensure_ascii=False))
    new.append(str(d))
pathlib.Path("/tmp/new_rooms.txt").write_text("\n".join(new)); print("new:", new)
