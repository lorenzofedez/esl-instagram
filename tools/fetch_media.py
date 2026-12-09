"""Download the latest public photos of Instagram business accounts (business_discovery).
Input: tools/fetch_media.txt (one handle per line). Output: tools/media/<handle>/NN.jpg + index.json
(permalink, caption, timestamp per photo) so we can credit the original post."""
import os, json, urllib.request, urllib.parse, pathlib
G = "https://graph.facebook.com/v23.0"
TOKEN = os.environ["IG_ACCESS_TOKEN"]; ME = os.environ.get("IG_USER_ID", "17841473849273606")
F = "media.limit(15){media_type,media_url,permalink,caption,timestamp,children{media_type,media_url}}"
for h in [l.strip().lstrip("@") for l in pathlib.Path("tools/fetch_media.txt").read_text().splitlines() if l.strip()]:
    d = pathlib.Path("tools/media") / h; d.mkdir(parents=True, exist_ok=True)
    q = urllib.parse.urlencode({"fields": f"business_discovery.username({h}){{{F}}}", "access_token": TOKEN})
    try:
        with urllib.request.urlopen(f"{G}/{ME}?{q}", timeout=30) as r:
            items = json.load(r)["business_discovery"].get("media", {}).get("data", [])
    except Exception as e:
        (d / "index.json").write_text(json.dumps({"error": str(e)})); continue
    idx, n = [], 0
    for m in items:
        url = m.get("media_url") if m.get("media_type") == "IMAGE" else None
        if m.get("media_type") == "CAROUSEL_ALBUM":
            url = next((c.get("media_url") for c in m.get("children", {}).get("data", []) if c.get("media_type") == "IMAGE"), None)
        if not url: continue
        n += 1; name = f"{n:02d}.jpg"
        try:
            urllib.request.urlretrieve(url, d / name)
            idx.append({"file": name, "permalink": m.get("permalink"), "timestamp": m.get("timestamp"), "caption": (m.get("caption") or "")[:200]})
        except Exception as e:
            idx.append({"file": name, "error": str(e)})
    (d / "index.json").write_text(json.dumps(idx, indent=1, ensure_ascii=False))
    print(h, len(idx))
