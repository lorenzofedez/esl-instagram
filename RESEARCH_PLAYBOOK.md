# Exchange Student Life — Weekly Research Playbook (Barcelona)

Purpose: every week, find, verify and select the best plans for international students (18–30) for the coming Monday–Sunday, without asking the founder. Output: a `week.json` file that the renderer turns into the "your week in barcelona" carousel.

## 1. The six clubs (fixed sections, fixed colours)
| Club | Colour | What goes in | Target items |
|---|---|---|---|
| social | #FFD84D | language exchanges, social dinners, meet-people events, dating events | 5–6 |
| sport | #B8F25A | run clubs, social workouts, yoga/pilates communities, hikes, beach volleyball, padel | 3–6 |
| creative | #FF9AAE | comedy/improv, art & pottery workshops, photo walks, writing, music jams | 2–6 |
| curious | #8FD6FF | talks, museums (free days), exhibitions, markets, festivals, city traditions | 3–5 |
| night | #B9A2FF | student/international parties, karaoke, beer pong, themed club nights, indie nights | 4–6 |
| underground | #FF6B4A | techno, house, electronic, alternative, queer/drag, concerts with a scene | 4–6 |

Students like more than Erasmus parties: always include techno/electronic and alternative culture, not only Erasmus nights.

## 2. Sources to check every week (in this order)
**Our own brands — always check first, include when verified (max ~20% of items):**
- friendsinbarcelona.com (event pages under /event-details/)
- erasmusbarcelona.es
- F3DEZ brands: only when an event with date, time and venue is published online

**Communities**
- Meetup (Meetup Pro API once connected; until then group pages): Barcelona Language Exchange, Barcelona Languages & Friends, Cultural Language Exchange BCN, BCN English & Spanish Conversation, Barcelona Casual Runners, Caffeine Social Club, Founders Running Club BCN
- luma.com/barcelona + individual Luma event pages
- barcelonadigitalnomads.com/barcelona-events-calendar
- barcelonainternationalsocial.com
- thecomedyclubhouse.es

**Nightlife / electronic**
- Sala Apolo / Nitsa (weekly: Nasty Mondays, Crappy Tuesdays; plus specials)
- Razzmatazz (notikumi.com/channel/razzmatazz, barcelona.cat venue page)
- Moog (moogbarcelona.com/es/agenda)
- ra.co promoter/venue pages (Brunch Electronik, INPUT, Laut, Macarena, City Hall)
- technobeatscloud.com venue pages

**City & culture (official first)**
- barcelona.cat (agenda, Nadal, museums free days), agenda500.barcelona.cat
- museum sites for free days (first Sunday of the month)

## 3. Verification rules (non-negotiable)
1. An item needs: exact date (or a clearly weekly event confirmed on the organiser's own page), venue, organiser, and a source URL.
2. Prefer the organiser's own page over aggregators. Aggregator-only items get tag "check".
3. If date/time on a page conflicts with itself, trust the calendar date and note it.
4. Drop anything that looks out of season or outdated (e.g. 06:00 "sunrise" activity in December).
5. Never invent prices. If unknown, use tag "tickets" (paid) or omit.
6. Recheck time-sensitive items the day before publishing.
7. Never present an external event as ours. "by" = real organiser.

## 4. Selection score (pick the best per club)
+3 free or under €10 · +2 open to newcomers / solo-friendly · +2 English-friendly · +2 social (you meet people) · +1 central location · +1 unique / not repeated last week · −3 low reliability · −2 tourist trap / very expensive.

## 5. Output format (week.json)
See `week_v5.json`: `week_label`, `verified`, `handle`, `cover {line1,line2,sub}`, `sections [{club,color,bg,items[{day,time,title,where,by,tags}]}]`.
Titles ≤ 38 characters. `where` ≤ 40 characters. Tags: platform (meetup/luma/ra), "free", price "from €X", "english".

## 6. Delivery
Render with `render_v5.py week.json out/`, then send the slides + caption + a source list (one URL per item) for approval. Flag every item tagged "check".
