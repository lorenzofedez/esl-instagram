"""Publish rooms/<id>/story.jpg as an Instagram Story on the room's city account.
Env: IG_ACCESS_TOKEN, IMAGE_BASE_URL (raw URL of the commit that contains story.jpg)
Usage: python rooms/publish_story.py rooms/<id> [--publish]"""
import os, sys, json, time, pathlib, urllib.request, urllib.parse
G = "https://graph.facebook.com/v23.0"; T = os.environ["IG_ACCESS_TOKEN"]
ACCOUNTS = {"barcelona": "17841455394281651",   # @barcelonarentroom
            "girona": "17841451065138248",      # @erasmus_girona
            "tarragona": "17841447855297769",   # @erasmus_tarragona
            "rome": "17841427166512284"}        # @erasmusexchangerome
def call(m, path, **p):
    p["access_token"] = T; d = urllib.parse.urlencode(p).encode()
    req = urllib.request.Request(f"{G}/{path}?{d.decode()}") if m == "GET" else urllib.request.Request(f"{G}/{path}", data=d, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e: sys.exit(f"Graph error {path}: {e.read().decode()}")
folder = pathlib.Path(sys.argv[1]); room = json.loads((folder / "room.json").read_text())
ig = ACCOUNTS.get(room["city"].strip().lower())
if not ig: print(f"No Instagram account for {room['city']}: skipped"); sys.exit(0)
url = f"{os.environ['IMAGE_BASE_URL'].rstrip('/')}/{folder.as_posix()}/story.jpg"
print("account", ig, "image", url)
if "--publish" not in sys.argv: print("DRY RUN"); sys.exit(0)
c = call("POST", f"{ig}/media", image_url=url, media_type="STORIES")["id"]
for _ in range(30):
    s = call("GET", c, fields="status_code")["status_code"]
    if s == "FINISHED": break
    if s in ("ERROR", "EXPIRED"): sys.exit(f"container failed: {s}")
    time.sleep(5)
mid = call("POST", f"{ig}/media_publish", creation_id=c)["id"]
(folder / "posted.json").write_text(json.dumps({"story_media_id": mid, "account": ig, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, indent=1))
print("PUBLISHED story", mid)
