"""Stops a nightlife post when a night has no verified price (@barcelonanightlife_f3dez).
Usage: python3 f3deznight/check_prices.py f3deznight/posts/<date>
Runs in build.py and again in publish.yml, right before publishing.

Every day in week.json needs "iso" (YYYY-MM-DD, the evening the night starts), and every venue needs:
  "source"       URL of that exact night: Fourvenues event page, or Notikumi for Shôko
  "source_says"  the entry conditions copied from that page
  "checked"      date the page was opened (today or yesterday)
  "free_list"    true only when that page has a free list for that night
Optional: "confirmed", what Lorenzo himself wrote about that club and that night, copied word for word.
It wins over the page. Write times as 1:00 or 01:00.
"""
import datetime
import json
import pathlib
import re
import sys
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

# The two links Lorenzo gave for prices (24 Dec 2026), on special nights too.
FOURVENUES = "fourvenues.com"
NOTIKUMI = "notikumi.com"
NOT_FREE = re.compile(r"\b(no|not|non è|non e|without|senza|sin|niente)\s+(a\s+)?(free|gratis|gratuit[ao])\b", re.I)
FREE_WORDS = re.compile(r"\b(free|gratis|gratuita?)\b|(?<!\d)0\s?€|€\s?0(?!\d)", re.I)


def host_ok(url, allowed):
    host = urlparse(url).hostname or ""
    return host == allowed or host.endswith("." + allowed)


def says_free(text):
    return bool(FREE_WORDS.search(NOT_FREE.sub("", text)))


def times(text):
    return {f"{int(h)}:{m}" for h, m in re.findall(r"(?<!\d)(\d{1,2}):(\d{2})(?!\d)", text)}


def check_venue(venue, today):
    problems = []
    name = venue["name"].lower()
    allowed = NOTIKUMI if name.startswith("shôko") else FOURVENUES
    if not host_ok(venue.get("source", ""), allowed):
        problems.append(f"source must be a page on {allowed}")
    try:
        age = (today - datetime.date.fromisoformat(venue.get("checked", ""))).days
        if not 0 <= age <= 1:
            problems.append(f"price checked on {venue['checked']}, check it again")
    except ValueError:
        problems.append("no check date")
    says = venue.get("source_says", "").strip()
    confirmed = venue.get("confirmed", "").strip()
    known = f"{says} {confirmed}"
    entry, until = venue["entry"], venue.get("until", "")
    if not says:
        problems.append("no entry conditions copied from the source")
    for price in re.findall(r"\d+(?:[.,]\d+)?", entry):
        if not re.search(rf"(?<!\d){re.escape(price)}(?!\d)", known):
            problems.append(f"price {price} is not in the source text")
    for time in times(until) - times(known):
        problems.append(f"time {time} is not in the source text")
    if "free" in f"{entry} {until}".lower():
        if not (says_free(confirmed) or venue.get("free_list") is True and says_free(says)):
            problems.append("post says free, but there is no free list in the source or in Lorenzo's answer")
    return problems


def check(folder, today=None):
    today = today or datetime.datetime.now(ZoneInfo("Europe/Madrid")).date()
    week = json.loads((pathlib.Path(folder) / "week.json").read_text(encoding="utf-8"))
    problems = []
    for day in week["days"]:
        try:
            night = datetime.date.fromisoformat(day.get("iso", ""))
        except ValueError:
            problems.append(f"{day['day']}: no iso date")
            continue
        if not re.search(rf"(?<!\d){night.day}(?!\d)", day["date"]):
            problems.append(f"{day['day']}: slide says {day['date']}, iso says {night}")
        for venue in day["venues"]:
            problems += [f"{night} {venue['name']}: {p}" for p in check_venue(venue, today)]
    return problems


if __name__ == "__main__":
    found = check(sys.argv[1])
    if found:
        sys.exit("NOT PUBLISHED, prices not verified:\n- " + "\n- ".join(found))
    print("prices verified")
