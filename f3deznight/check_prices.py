"""Stops a nightlife post when a night has no verified price (@barcelonanightlife_f3dez).
Usage: python3 f3deznight/check_prices.py f3deznight/posts/<date>
Runs in build.py and again in publish.yml, right before publishing.

Every day in week.json needs "iso" (YYYY-MM-DD, the evening the night starts), and every venue needs:
  "source"       URL of that exact night: Fourvenues event page, or Notikumi for Shôko
  "source_says"  the entry conditions copied from that page
  "checked"      date the page was opened (today or yesterday)
  "free_list"    true only when that page has a free list for that night
Write times as 1:00 or 01:00.

Venue rules come from the list Lorenzo sent on 2 Jan 2027 (PLAYBOOK.md, "Venue rules").
On its normal weekdays (FREE_DAYS) a club is free with the F3DEZ flyer even when Fourvenues shows tickets
only. Then the venue also needs "special": false, after checking that the page names no concert, guest
artist or special party. With "special": true, or on another weekday, a free night needs a free list on the
page or an answer from Lorenzo. answers.json holds his answers, in his own words, one per club and night:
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
# Normal nights, free with the flyer; Monday is 0.
FREE_DAYS = {
    "sutton": (2, 3, 4, 5), "downtown": (3, 4, 5), "twenties": (3, 4, 5), "ku": (0, 1, 3, 4, 5, 6),
    "opium": (6, 0, 1, 2, 3), "carpe diem": (4,), "la biblio": (3, 4, 5),
    "velissima": (6,),
}
# Weekdays still open with Lorenzo: these need an answer for the night. None now (Sutton Thursday settled 2 Jan 2027).
ASK_FIRST = {}
# The F3DEZ flyer does not work there, and our last slide is the flyer.
NO_FLYER = ("hype", "nix", "la fira", "quartier", "otto zutz")
# Free until this hour with the flyer, whatever the page says (Lorenzo, 23 and 24 Dec 2026).
FREE_UNTIL = {"ku": "0:30", "sutton": "1:00"}
# Never in a post on these weekdays, whatever the page says (Lorenzo, 2 Jan 2027).
NEVER_ON = {"shoko": (0, 1), "downtown": (0, 1, 2)}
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


def club_of(name):
    """'Shôko' -> 'shoko', 'La Biblio Club' -> 'la biblio'."""
    name = name.lower().replace("ô", "o").strip()
    clubs = [*FREE_DAYS, *NEVER_ON, *NO_FLYER]
    return next((c for c in clubs if name == c or name.startswith(c + " ")), name)


def check_venue(venue, night, answers, today):
    problems = []
    name = venue["name"].lower()
    club = club_of(name)
    weekday = night.weekday()
    if club in NO_FLYER:
        problems.append("the F3DEZ flyer does not work at this club: take it out")
    if weekday in NEVER_ON.get(club, ()):
        problems.append("Lorenzo does not want this club on this weekday: take it out")
    # Velissima is on neither link; its page is on Lorenzo's own site.
    allowed = {"shoko": NOTIKUMI, "velissima": "friendsinbarcelona.com"}.get(club, FOURVENUES)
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
    paid_party = (night.month, night.day) in PAID_PARTIES
    free_list = venue.get("free_list") is True and says_free(says) and not paid_party
    normal = weekday in FREE_DAYS.get(club, ()) and not paid_party
    ask = weekday in ASK_FIRST.get(club, ()) and not answer
    by_rule = normal and venue.get("special") is False and not ask
    house_time = FREE_UNTIL.get(club) or ("19:00" if club == "velissima" else "1:00" if by_rule and not free_list else None)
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
    if answer:
        if post_free != answer["free"]:
            problems.append(f"post does not match Lorenzo's answer: {answer['words']}")
    elif ask:
        problems.append("Lorenzo has not settled this club on this weekday: ask about this night or leave it out")
    elif post_free and not free_list and not by_rule:
        problems.append("post says free, but there is no free list, no answer from Lorenzo and no normal night (\"special\": false)")
    elif not post_free and normal and venue.get("special") is not True:
        problems.append("free with the flyer on a normal night, but shown as paid: check for a special night")
    want = "23+" if club == "sutton" and weekday in (4, 5) else "18+" if club == "downtown" else None
    if club == "velissima" and (weekday != 6 or until.lower() != "from 19:00"):
        problems.append('Velissima: Sundays only, until = "from 19:00", no end of free entry (Lorenzo has not said it)')
    if want and venue.get("age") != want:
        problems.append(f"age must be {want}")
    if not venue.get("age"):
        problems.append("no age")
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
