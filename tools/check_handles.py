"""Look up Instagram business/creator accounts with the Graph API business_discovery endpoint.
Input: tools/check_handles.txt (one handle per line, no @). Output: tools/check_handles.json
Each result: username, name, biography, website, followers_count — or error (not found / not a business account).
Only public profile data is read."""
import os, json, urllib.request, urllib.parse, pathlib
G = "https://graph.facebook.com/v23.0"
TOKEN = os.environ["IG_ACCESS_TOKEN"]; ME = os.environ.get("IG_USER_ID", "17841473849273606")
out = {}
for h in [l.strip().lstrip("@") for l in pathlib.Path("tools/check_handles.txt").read_text().splitlines() if l.strip()]:
    q = urllib.parse.urlencode({"fields": f"business_discovery.username({h}){{username,name,biography,website,followers_count}}", "access_token": TOKEN})
    try:
        with urllib.request.urlopen(f"{G}/{ME}?{q}", timeout=30) as r:
            out[h] = json.load(r).get("business_discovery", {})
    except urllib.error.HTTPError as e:
        out[h] = {"error": json.loads(e.read().decode()).get("error", {}).get("message", "error")}
pathlib.Path("tools/check_handles.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(json.dumps(out, indent=1, ensure_ascii=False))
