"""Stops a nightlife post when a night has no verified price (@barcelonanightlife_f3dez).
Usage: python3 f3deznight/check_prices.py f3deznight/posts/<date>
Runs in build.py and again in publish.yml, right before publishing.

Every day in week.json needs "iso" (YYYY-MM-DD, the evening the night starts), and every venue needs:
  "source"       URL of that exact night: Fourvenues event page, or Notikumi for Shôko
  "source_says"  the entry conditions copied from that page
  "checked"      date the page was opened (today or yesterday)
  "free_list"    true only when that page has a free list for that night
Write times as 1:00 or 01:00.

Sutton, Downtown, Twenties and KU are normally free with the F3DEZ flyer (Lorenzo, 24 Dec 2026), even when
Fourvenues shows tickets only. If the page has no free list for one of them, Lorenzo must be asked about
that night. answers.json holds what he replied, in his own words, one entry per club and night:
  {"club", "date": "YYYY-MM-DD", "free": true/false, "until": "1:00", "conditions", "words", "said"}
His answer wins over the page. New Year's Eve and Halloween are always paid unless he says otherwise.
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
ANSWERS = pathlib.Path(__file__).parent / "answers.json"
USUALLY_FREE = ("sutton", "downtown", "twenties", "ku")
# Free until this hour with the flyer, whatever the page says (Lorenzo, 23 and 24 Dec 2026).
FREE_UNTIL = {"ku": "0:30", "sutton": "1:00"}
# Nights a club must never be in a post, whatever its page says; Monday is 0 (Lorenzo, 2 Jan 2027).
NEVER_ON = {"shôko": (0, 1), "shoko": (0, 1)}
PAID_PARTIES = {(12, 31), (10, 31)}
NOT_FREE = re.compile(r"\b(no|not|non è|non e|without|senza|sin|niente)\s+(a\s+)?(free|gratis|gratuit[ao])\b", re.I)
FREE_WORDS = re.compile(r"\b(free|gratis|gratuita?)\b|(?<!\d)0\s?€|€\s?0(?!\d)", re.I)


def host_ok(url, allowed):
    host = urlparse(url).hostname or ""
    return host == allowed or host.endswith("." + allowed)


def says_free(text):
    return bool(FREE_WORDS.search(NOT_FREE.sub("", text)))


def times(text):
    return {f"{int(h)}:{m}" for h, m in re.findall(r"(?<!\d)(\d{1,2}):(\d{2})(?!\d)", text)}


def find_answer(name, night, answers):
    for a in answers:
        if name.startswith(a["club"].lower()) and a["date"] == night.isoformat():
            return a
    return None


def check_venue(venue, night, answers, today):
    problems = []
    name = venue["name"].lower()
    if night.weekday() in NEVER_ON.get(name.split()[0], ()):
        problems.append("Lorenzo does not want this club on this weekday: take it out")
    allowed = NOTIKUMI if name.startswith(("shôko", "shoko")) else FOURVENUES
    if not host_ok(venue.get("source", ""), allowed):
        problems.append(f"source must be a page on {allowed}")
    try:
        age = (today - datetime.date.fromisoformat(venue.get("checked", ""))).days
        if not 0 <= age <= 1:
            problems.append(f"price checked on {venue['checked']}, check it again")
    except ValueError:
        problems.append("no check date")
    says = venue.get("source_says", "").strip()
    answer = find_answer(name, night, answers)
    known = f"{says} {answer['until']} {answer['conditions']}" if answer else says
    entry, until = venue["entry"], venue.get("until", "")
    post_free = "free" in f"{entry} {until}".lower()
    house_time = FREE_UNTIL.get(name.split()[0])
    if post_free and house_time and not answer:
        known += f" {house_time}"
        if times(until) != {house_time}:
            problems.append(f"free until {house_time} is the rule for this club")
    if not says:
        problems.append("no entry conditions copied from the source")
    for price in re.findall(r"\d+(?:[.,]\d+)?", entry):
        if not re.search(rf"(?<!\d){re.escape(price)}(?!\d)", known):
            problems.append(f"price {price} is not in the source text")
    for time in times(until) - times(known):
        problems.append(f"time {time} is not in the source text")
    paid_party = (night.month, night.day) in PAID_PARTIES
    free_list = venue.get("free_list") is True and says_free(says) and not paid_party
    if answer:
        if post_free != answer["free"]:
            problems.append(f"post does not match Lorenzo's answer: {answer['words']}")
    elif post_free and not free_list:
        problems.append("post says free, but the source has no free list and Lorenzo has not confirmed it")
    elif not post_free and not paid_party and name.split()[0] in USUALLY_FREE:
        problems.append("normally free with the flyer, but shown as paid: ask Lorenzo about this night")
    return problems


def check(folder, today=None):
    today = today or datetime.datetime.now(ZoneInfo("Europe/Madrid")).date()
    week = json.loads((pathlib.Path(folder) / "week.json").read_text(encoding="utf-8"))
    answers = json.loads(ANSWERS.read_text(encoding="utf-8"))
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
            problems += [f"{night} {venue['name']}: {p}" for p in check_venue(venue, night, answers, today)]
    return problems


if __name__ == "__main__":
    found = check(sys.argv[1])
    if found:
        sys.exit("NOT PUBLISHED, prices not verified:\n- " + "\n- ".join(found))
    print("prices verified")
