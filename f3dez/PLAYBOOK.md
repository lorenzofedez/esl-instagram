# F3DEZ Sport & Social — weekly sport post (@f3dezbarcelona)

Fully automatic (founder decision, 5 Dec 2026): every Monday research the sport plans for Monday–Sunday, build the carousel and publish it on @f3dezbarcelona. No approval step.

## Slides (render_f3dez.py)
1. Cover "THIS WEEK" (B&W F3DEZ photo, week number, date, stats, sports list, "swipe for the plan").
2. WEEKLY SCHEDULE — our F3DEZ sessions only, footer "LINK IN BIO TO JOIN".
3. MORE SPORT IN BCN — 6–8 good external sport plans with "book: meetup/luma/…".
4. Closing slide "COME TRAIN WITH US".

## Our sessions (slide 2) — source of truth
- friendsinbarcelona.com/sport → "Next sessions" (exact dates for this week) + "Weekly Sports Schedule".
- erasmusbarcelona.es event pages (hyroxclass, erasmus-workout-outside-girly, erasmus-beach-volleyball-tournament-01…; data in `__NEXT_DATA__` → props.pageProps.seo.event).
- meetup.com/makefriendsinbarcelona (F3DEZ Running Club etc.).
- **Paddle surf: always use the friendsinbarcelona.com page** (friendsinbarcelona.com/event-details/sunrise-paddle-surf-1): every day 06:00, meet at Carrer Almirall Aixada 32 (Barceloneta), €15 incl. board & instructor. Bookings only on friendsinbarcelona.com (link in bio). Never use the SeaYou / erasmusbarcelona.es version of it.
- Only sport (run, HIIT, HYROX, workout, pilates/yoga, beach volley, padel, paddle surf…). No parties, no beer pong, no trips.
- Include a session only if it is scheduled for this week (Next sessions / event page date). Recurring daily items (sunrise paddle surf) → day "DAILY", put last.
- Max 8 rows. Order by day/time.

## Other sport in Barcelona (slide 3)
- Meetup find (Sports & Fitness, Barcelona, this week), luma.com/barcelona (api2.luma.com/discover/get-paginated-events?discover_place_api_id=discplace-WcS4REeayDPXV4n, times UTC → Europe/Madrid), Eventbrite/Fever for races, padel, climbing, yoga.
- Pick 6–8, varied (running, yoga, padel, volley, hiking, climbing…), open to newcomers, in Barcelona (no online events). Prefer free/cheap and English-friendly.
- NEVER include events from Bluvita / Blu Vita, erasmusbarcelona.org or erasmusbarcelona.com.
- Every item verified for this week's date with a source URL. Never invent prices; put price in `sub` only if stated.

## week.json (see templates/week_example.json)
`week_label` "7 — 13 December", `week_num` ISO week, `range` "7 — 13 DEC 2026", `cover_photo` rotate photos/cover1..6.jpg (use cover number = ISO week % 6 + 1), `sports` (≤7 words), `f3dez` [{day "TUE 8", title UPPERCASE ≤ 22 chars, sub "Venue · area · €X" ≤ 42 chars, time "18:00", free true/false, ig "f3dezbarcelona"}], `others` [{… plus book "meetup|luma|fever|eventbrite", ig organiser handle only if shown on their own page/profile (Luma host profiles count), else ""}].

## Caption (caption.txt), English, short — see "Must not look AI-made" below for tone and emojis
```
This week in SPORTS Barcelona 🗓️ 7–13 December

🔥 F3DEZ SESSIONS (link in bio to join)
• Tue 8 18:00 · HIIT + Run · Maka Maka · free
…

🏃 MORE SPORT IN BCN
• Mon 7 18:00 · Vinyasa yoga · Roots Yoga (meetup)
…

Come solo or bring a friend. Save it & send it to your training buddy 💪
#barcelona #runclubbarcelona #hyrox #barcelonasport #f3dez #expatsbarcelona #erasmusbarcelona
```
No @handles in the caption (organisers are tagged on slide 3 automatically via tags.json).

## Build & publish
`python3 f3dez/build.py f3dez/posts/<monday>/week.json` → check every slide image (no overflow), save sources.md, commit, push to main. The GitHub Action publishes any new `f3dez/posts/*/caption.txt` to @f3dezbarcelona.

## Cover = top priority (founder, 6 Dec 2026)
The cover slide and the first line of the caption are the most important part of the post: they decide whether people stop scrolling. Before pushing, open slide_01 and check: correct week dates and week number, title fully visible and big, photo clean (no cut faces, text readable). The caption's first line must be a short, strong hook naming the week (e.g. "Your week in Barcelona 🗓️ 7–13 Dec — 20 plans, 6 free").

## Must not look AI-made (founder, 23 Dec 2026) — overrides the caption example above
- Photos: only real F3DEZ photos (photos/cover*.jpg) or properly licensed real photos. Never AI-generated photos or AI groups of people. Before pushing, open slide_01: the photo must be sharp and the people in it must look good (no blur, no closed eyes, no awkward faces, no cut heads). If the rotation photo fails this, use another cover*.jpg; if none works, do not publish and report it.
- Caption: write it like a real person from the club. Natural, simple English, no marketing phrases ("ultimate", "don't miss", "level up"…). Max 2–3 emojis in the whole caption; section headers in plain text ("Our sessions (link in bio to join)", "More sport in BCN"). The first line is a short, specific hook about this week (e.g. "Christmas week: the sea is cold, the run club is on break, the paddle surf isn't."), different every week, not a template.
- Variety: don't repeat last week's hook, cover photo or sports order. Look at the previous week's folder before writing.
