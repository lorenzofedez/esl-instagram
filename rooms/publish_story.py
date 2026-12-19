"""Publish rooms/<id>/story.jpg as an Instagram Story on the room's city account,
and for cities in FEED_CITIES also rooms/<id>/post.jpg as a feed post with a caption.
Env: IG_ACCESS_TOKEN, IMAGE_BASE_URL (raw URL of the commit that contains the images)
Usage: python rooms/publish_story.py rooms/<id> [--publish]
posted.json records what went out, so nothing is ever posted twice."""
import os, sys, json, time, datetime, pathlib, urllib.request, urllib.parse
G = "https://graph.facebook.com/v23.0"; T = os.environ["IG_ACCESS_TOKEN"]
ACCOUNTS = {"barcelona": "17841455394281651",   # @barcelonarentroom
            "girona": "17841451065138248",      # @erasmus_girona
            "tarragona": "17841447855297769",   # @erasmus_tarragona
            "rome": "17841427166512284"}        # @erasmusexchangerome
FEED_CITIES = {"girona", "barcelona", "tarragona"}   # these cities also get a feed post, not only a Story
TYPES = {"room": "Private room", "apartment": "Entire apartment", "residence": "Student residence"}
TAGS = {"girona": "#girona #erasmusgirona #udg #gironastudents #roomgirona #habitaciongirona #erasmus",
        "tarragona": "#tarragona #erasmustarragona #urv #tarragonastudents #roomtarragona #habitaciontarragona #erasmus",
        "barcelona": "#barcelona #roombarcelona #habitacionbarcelona #erasmusbarcelona #studentroom #pisocompartido #erasmus"}
def call(m, path, **p):
    p["access_token"] = T; d = urllib.parse.urlencode(p).encode()
    req = urllib.request.Request(f"{G}/{path}?{d.decode()}") if m == "GET" else urllib.request.Request(f"{G}/{path}", data=d, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e: sys.exit(f"Graph error {path}: {e.read().decode()}")
folder = pathlib.Path(sys.argv[1]); room = json.loads((folder / "room.json").read_text())
ig = ACCOUNTS.get(room["city"].strip().lower())
if not ig: print(f"No Instagram account for {room['city']}: skipped"); sys.exit(0)
base = os.environ['IMAGE_BASE_URL'].rstrip('/')
city = room["city"].strip().lower()
want_post = city in FEED_CITIES and (folder / "post.jpg").exists()
posted_file = folder / "posted.json"
posted = json.loads(posted_file.read_text()) if posted_file.exists() else {}
print("account", ig, "story", "done" if posted.get("story_media_id") else "todo",
      "| post", ("done" if posted.get("post_media_id") else "todo") if want_post else "off")
def nice(d):
    try: return datetime.date.fromisoformat(d).strftime("%-d %B %Y")
    except Exception: return d or "now"
def caption(r):
    bills = {"included": "bills included", "fixed": f"+ €{r.get('bills_amount')} bills", "variable": "+ bills"}.get(r.get("bills"), "")
    lines = [f"🏠 {TYPES.get(r.get('type'), 'Room')} for rent in {r['city']} · {r.get('area', '')}",
             f"💶 €{r.get('rent')}/month · {bills}",
             f"📅 Available from {nice(r.get('available_from'))}"]
    if r.get("min_stay"): lines.append(f"⏳ Minimum stay: {r['min_stay']}")
    lines += ["✅ Verified by Exchange Student Life: we checked the room on a video call with the landlord.", "",
              "👉 Want it? Link in bio → \"I'm looking for a place\".", "",
              "🔑 Landlord? List your room for free: link in bio.", "", TAGS.get(city, "#erasmus #studentroom")]
    return "\n".join(lines)
if want_post: print("--- caption ---\n" + caption(room) + "\n---")
if "--publish" not in sys.argv: print("DRY RUN"); sys.exit(0)
def now(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
def go(**p):
    c = call("POST", f"{ig}/media", **p)["id"]
    for _ in range(30):
        s = call("GET", c, fields="status_code")["status_code"]
        if s == "FINISHED": break
        if s in ("ERROR", "EXPIRED"): sys.exit(f"container failed: {s}")
        time.sleep(5)
    return call("POST", f"{ig}/media_publish", creation_id=c)["id"]
def save(): posted_file.write_text(json.dumps(posted, indent=1))
if not posted.get("story_media_id"):
    posted.update(story_media_id=go(image_url=f"{base}/{folder.as_posix()}/story.jpg", media_type="STORIES"), account=ig, at=now())
    save(); print("PUBLISHED story", posted["story_media_id"])
if want_post and not posted.get("post_media_id"):
    posted.update(post_media_id=go(image_url=f"{base}/{folder.as_posix()}/post.jpg", caption=caption(room)), post_at=now())
    save(); print("PUBLISHED post", posted["post_media_id"])
