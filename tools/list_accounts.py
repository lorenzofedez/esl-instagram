"""List Facebook Pages and linked Instagram accounts the token can publish to. Output: tools/accounts.json (no tokens saved)."""
import os, json, urllib.request, urllib.parse, pathlib
G="https://graph.facebook.com/v23.0"; T=os.environ["IG_ACCESS_TOKEN"]
def get(path, **p):
    p["access_token"]=T
    with urllib.request.urlopen(f"{G}/{path}?{urllib.parse.urlencode(p)}",timeout=30) as r: return json.load(r)
out=[]
try:
    d=get("me/accounts",fields="name,instagram_business_account{id,username,name,followers_count}",limit=100)
    for pg in d.get("data",[]):
        out.append({"page":pg.get("name"),"ig":pg.get("instagram_business_account")})
except Exception as e:
    out.append({"error":str(e)})
pathlib.Path("tools/accounts.json").write_text(json.dumps(out,indent=1,ensure_ascii=False)); print(out)
# run 2026-12-09T17:59:38Z
# run 2026-12-09T18:28:58Z
# run 2026-12-09T19:34:33Z
# run 2026-12-09T19:36:39Z
