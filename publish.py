"""Publish a weekly carousel to Instagram via the Graph API.

Env:
  IG_ACCESS_TOKEN  system-user token (GitHub secret)
  IG_USER_ID       Instagram business account id (default: @exchangestudentlife_bcn)
  IMAGE_BASE_URL   public base URL where the post folder is served
  GRAPH_VERSION    optional, default v23.0
Usage:
  python publish.py posts/2026-11-30            # dry run: checks only
  python publish.py posts/2026-11-30 --publish  # really publishes
"""
import os, sys, time, json, pathlib, urllib.request, urllib.parse

GRAPH = f"https://graph.facebook.com/{os.environ.get('GRAPH_VERSION', 'v23.0')}"
TOKEN = os.environ["IG_ACCESS_TOKEN"]
IG_USER = os.environ.get("IG_USER_ID", "17841473849273606")
BASE = os.environ["IMAGE_BASE_URL"].rstrip("/")


class GraphError(Exception):
    pass


def call(method, path, **params):
    try:
        return _call(method, path, **params)
    except GraphError as e:
        sys.exit(str(e))


def _call(method, path, **params):
    params["access_token"] = TOKEN
    data = urllib.parse.urlencode(params).encode()
    url = f"{GRAPH}/{path}"
    if method == "GET":
        req = urllib.request.Request(f"{url}?{data.decode()}")
    else:
        req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise GraphError(f"Graph API error on {path}: {e.read().decode()}")


def wait_ready(container_id):
    for _ in range(30):
        s = call("GET", container_id, fields="status_code")["status_code"]
        if s == "FINISHED":
            return
        if s in ("ERROR", "EXPIRED"):
            sys.exit(f"container {container_id} failed: {s}")
        time.sleep(5)
    sys.exit(f"container {container_id} not ready in time")


def main():
    folder = pathlib.Path(sys.argv[1])
    really = "--publish" in sys.argv
    slides = sorted(folder.glob("slide_*.jpg"))
    cap = folder / "caption.txt"
    if not cap.exists() and not really and (folder / "caption.ready").exists():
        cap = folder / "caption.ready"  # staged post: dry run checks it before it goes live
    caption = cap.read_text(encoding="utf-8").strip()
    if not 2 <= len(slides) <= 10:
        sys.exit(f"carousel needs 2-10 slides, found {len(slides)}")

    me = call("GET", IG_USER, fields="username")
    print(f"account: @{me['username']} | slides: {len(slides)} | caption: {len(caption)} chars")
    urls = [f"{BASE}/{folder.as_posix()}/{s.name}" for s in slides]
    tags_file = folder / "tags.json"
    for s, u in zip(slides, urls):
        t = json.loads(tags_file.read_text()).get(s.name, []) if tags_file.exists() else []
        print("  ", u, ("tags: @" + " @".join(t)) if t else "")
    if not really:
        print("DRY RUN: nothing published. Add --publish to post.")
        return

    tags_file = folder / "tags.json"
    tags = json.loads(tags_file.read_text()) if tags_file.exists() else {}
    children = []
    for s, u in zip(slides, urls):
        extra = {}
        handles = tags.get(s.name, [])
        if handles:  # spread tags across the slide; they only show when tapped
            extra["user_tags"] = json.dumps([{"username": h, "x": round(0.2 + 0.6 * k / max(len(handles) - 1, 1), 2), "y": 0.9}
                                             for k, h in enumerate(handles)])
        try:
            c = _call("POST", f"{IG_USER}/media", image_url=u, is_carousel_item="true", **extra)["id"]
        except GraphError as err:
            if not extra:
                sys.exit(str(err))
            print(f"WARNING: tags rejected on {s.name} ({err}); retrying one by one")
            ok = []
            for h in handles:  # keep only handles Instagram accepts
                try:
                    _call("POST", f"{IG_USER}/media", image_url=u, is_carousel_item="true",
                          user_tags=json.dumps([{"username": h, "x": 0.5, "y": 0.9}]))
                    ok.append(h)
                except GraphError:
                    print(f"WARNING: dropping invalid tag @{h}")
            extra = {"user_tags": json.dumps([{"username": h, "x": round(0.2 + 0.6 * k / max(len(ok) - 1, 1), 2), "y": 0.9}
                                              for k, h in enumerate(ok)])} if ok else {}
            c = call("POST", f"{IG_USER}/media", image_url=u, is_carousel_item="true", **extra)["id"]
        wait_ready(c)
        children.append(c)
    parent = call("POST", f"{IG_USER}/media", media_type="CAROUSEL",
                  children=",".join(children), caption=caption)["id"]
    wait_ready(parent)
    post = call("POST", f"{IG_USER}/media_publish", creation_id=parent)["id"]
    link = call("GET", post, fields="permalink").get("permalink")
    print(f"PUBLISHED: {link}")


if __name__ == "__main__":
    main()
