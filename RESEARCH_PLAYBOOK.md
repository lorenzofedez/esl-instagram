# Exchange Student Life — Weekly Research Playbook (Barcelona)

Purpose: every week, find, verify and select the best plans for international students (18–30) for the coming Monday–Sunday, **without asking the founder**, and publish the "your week in barcelona" carousel on @exchangestudentlife_bcn automatically.

Founder direction (approved design v8): **simple and readable above all.** 4 categories, 5 events each (~20 total), cover photo in full colour, inner slides dark with faint photo. Every event must tell people **what they'll do** and **where to book**. Quality over quantity. Publishing is fully automatic (founder decision, 4 Dec 2026) — no approval step.

## 0. Hard exclusions (check every event)
- Never list events from **erasmusbarcelona.org**, **erasmusbarcelona.com** or **Bluvita**. Scan each event/organiser page for these names before including it. (Our own site is erasmusbarcelona**.es** — that one is ours and allowed.)

## 1. Categories (fixed colours) — 5 events each
| Category | Colour | Photo | Kicker | What goes in |
|---|---|---|---|---|
| social | #FFD84D | photos/social.jpg | meet new people | language exchanges, quizzes, afterworks, picnics, sip & paint, meet-people events |
| sport | #B8F25A | photos/sport.jpg | move with others | run clubs, HYROX, hikes, yoga, beach volleyball, social workouts |
| creative | #FF9AAE | photos/creative.jpg | make something | crafts, ceramics, film, photo walks, comedy/writing, free museum days |
| nightclubs | #B9A2FF | photos/night.jpg | dance till late | guestlists, club nights, techno/house (Apolo/Nitsa, LAUT, INPUT…), beer pong |

## 2. Each event row (week.json item)
`{"day":"TUE 8","time":"18:00","title":"...","where":"Venue, area","price":"free|€10 (only if stated)","what":"a → b → c","book":"meetup|luma|fever|RA|apolo|walk in|LINK IN BIO","mine":true/false,"ig":"handle or empty"}`
- Title ≤ ~34 chars, `where` ≤ ~30 chars, `what` ≤ ~38 chars so rows never wrap badly.
- Our own events: `"book":"LINK IN BIO"`, `"mine":true` (yellow chip + ESL badge). Aim for 1–2 of ours per category, max ~40% of the post.
- Days run Monday→Sunday of the target week. Recurring daily items: `"day":"DAILY"` is fine.

## 3. Sources — search the whole internet, not only Meetup
- **Our own events (always include the best ones):** erasmusbarcelona.es (event pages /events/<slug>; data in `__NEXT_DATA__` → props.pageProps.seo.event), friendsinbarcelona.com (/event-details/...), our Meetup groups meetup.com/students-in-barcelona and meetup.com/makefriendsinbarcelona, our Luma calendars luma.com/makefriendsinbarcelona (F3DEZ Barcelona) and the Erasmus Exchange Barcelona calendar. Recurring: F3DEZ Running Club (Tue/Thu 18:00), F3DEZ guestlist (daily 23:00), HYROX class (Sat), salsa & bachata, beer pong.
- **Meetup:** meetup.com/find (Barcelona, date range).
- **Luma:** luma.com/barcelona; `api.lu.ma/discover/get-paginated-events?discover_place_api_id=discplace-WcS4REeayDPXV4n` (times UTC → +1h).
- **Fever, Eventbrite, Xceed, Dice, Songkick** for workshops, concerts, clubs.
- **Resident Advisor:** ra.co/events/es/barcelona?startDate=YYYY-MM-DD.
- **Ajuntament:** barcelona.cat (agenda, Nadal), guia.barcelona.cat, agenda500.barcelona.cat; museum free days (first Sunday of the month).

## 4. Organiser tags — ON (founder decision 4 Dec 2026)
- Each slide tags the Instagram accounts of the organisers on it (in-photo tags, visible when tapped). No @handles in the caption.
- Fill the `ig` field (handle without @) for every item where the organiser's Instagram is shown **on their own event/organiser page or official site**. Never guess a handle; if you can't find it, leave `ig` empty.
- Our own events: @f3dezbarcelona for run club / sport / F3DEZ community, @barcelonanightlife_f3dez for nightlife and guestlist.
- `build.py` writes `tags.json` automatically from the `ig` fields. If Instagram rejects a handle, `publish.py` drops it and still publishes.

## 5. Verification rules
1. Exact date, venue, organiser and a source URL for every item; drop anything you cannot verify for the target week.
2. Never invent prices; "free" only when stated.
3. Never present an external event as ours.
4. Prefer organiser pages over aggregators.

## 6. Delivery (automatic)
1. Folder `posts/<monday YYYY-MM-DD>/` with `week.json` (format: templates/week_example.json; week_label like "7 — 13 December"; handle "@exchangestudentlife_bcn"; cover_photo photos/cover.jpg; end_photo photos/end.jpg) and `caption.txt` (format: posts/2026-11-30/caption.txt — headline, one line per plan grouped by category with the book tag, "Our events (ESL) → link in bio.", hashtags; no other organisers' @handles).
2. `python3 build.py posts/<date>/week.json` → slide_01..06.jpg. Look at every slide; fix overflowing text and rebuild.
3. Also save `sources.md` in the folder (one URL per item).
4. Commit and push to `main`. The GitHub Action publishes any newly added `posts/*/caption.txt` folder to Instagram automatically. Never re-push or modify an already published week's caption.txt (it would not republish, but don't touch old weeks).

## Cover = top priority (founder, 6 Dec 2026)
The cover slide and the first line of the caption are the most important part of the post: they decide whether people stop scrolling. Before pushing, open slide_01 and check: correct week dates and week number, title fully visible and big, photo clean (no cut faces, text readable). The caption's first line must be a short, strong hook naming the week (e.g. "Your week in Barcelona 🗓️ 7–13 Dec — 20 plans, 6 free").
