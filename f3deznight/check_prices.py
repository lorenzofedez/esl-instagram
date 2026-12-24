"""Stops a nightlife post when a night has no verified price (@barcelonanightlife_f3dez).
Usage: python3 f3deznight/check_prices.py f3deznight/posts/<date>
Runs in build.py and again in publish.yml, right before publishing.

Every day in week.json needs "iso" (YYYY-MM-DD, the evening the night starts), and every venue needs:
  "source"       URL of that exact night: Fourvenues event page, or Notikumi for Shôko
  "source_says"  the entry conditions copied from that page
  "checked"      date the page was opened (today or yesterday)
  "free_list"    true only when that page has a free list for that night
Write times as 1:00 or 01:00.

exceptions.json holds the nights that are free with the F3DEZ list by internal agreement, even when the
page shows tickets only. Only Lorenzo's own words go there. An entry has "date" (one night), "weekday"
(e.g. "Friday") or neither (every night). On special nights only an entry with that exact date counts,
and New Year's Eve and Halloween are always paid without one.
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
EXCEPTIONS = pathlib.Path(__file__).parent / "exceptions.json"
PAID_PARTIES = {(12, 31), (10, 31)}
SPECIAL = PAID_PARTIES | {(12, 24), (12, 25), (1, 1), (1, 5), (6, 23)}
SOLD_OUT = re.compile(r"sold\s*out|agotad[oa]", re.I)
NOT_FREE = re.compile(r"\b(no|not|non è|non e|without|senza|sin|niente)\s+(a\s+)?(free|gratis|gratuit[ao])\b", re.I)
FREE_WORDS = re.compile(r"\b(free|gratis|gratuita?)\b|(?<!\d)0\s?€|€\s?0(?!\d)", re.I)


def host_ok(url, allowed):
    host = urlparse(url).hostname or ""
    return host == allowed or host.endswith("." + allowed)


def says_free(text):
    return bool(FREE_WORDS.search(NOT_FREE.sub("", text)))


def times(text):
    return {f"{int(h)}:{m}" for h, m in re.findall(r"(?<!\d)(\d{1,2}):(\d{2})(?!\d)", text)}


def find_exception(name, night, exceptions):
    ours = [e for e in exceptions if name.lower().startswith(e["club"].lower())]
    for e in ours:
        if e["date"] == night.isoformat():
            return e
    if (night.month, night.day) in SPECIAL:
        return None
    for e in ours:
        if not e["date"] and e["weekday"] in ("", night.strftime("%A")):
            return e
    return None


def check_venue(venue, night, exceptions, today):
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
    exception = find_exception(name, night, exceptions)
    known = f"{says} {exception['free_until']} {exception['conditions']}" if exception else says
    entry, until = venue["entry"], venue.get("until", "")
    if not says:
        problems.append("no entry conditions copied from the source")
    for price in re.findall(r"\d+(?:[.,]\d+)?", entry):
        if not re.search(rf"(?<!\d){re.escape(price)}(?!\d)", known):
            problems.append(f"price {price} is not in the source text")
    for time in times(until) - times(known):
        problems.append(f"time {time} is not in the source text")
    if "free" in f"{entry} {until}".lower():
        paid_party = (night.month, night.day) in PAID_PARTIES
        free_list = venue.get("free_list") is True and says_free(says) and not paid_party
        if not (exception or free_list):
            problems.append("post says free, but the source has no free list and Lorenzo gave no exception")
        elif not free_list and not exception["date"] and SOLD_OUT.search(says):
            problems.append("post says free, but the source says sold out")
    return problems


def check(folder, today=None):
    today = today or datetime.datetime.now(ZoneInfo("Europe/Madrid")).date()
    week = json.loads((pathlib.Path(folder) / "week.json").read_text(encoding="utf-8"))
    exceptions = json.loads(EXCEPTIONS.read_text(encoding="utf-8"))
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
            problems += [f"{night} {venue['name']}: {p}" for p in check_venue(venue, night, exceptions, today)]
    return problems


if __name__ == "__main__":
    found = check(sys.argv[1])
    if found:
        sys.exit("NOT PUBLISHED, prices not verified:\n- " + "\n- ".join(found))
    print("prices verified")
