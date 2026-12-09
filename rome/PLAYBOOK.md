# Erasmus Roma autopilot — @erasmusexchangerome

Read this whole file before building a post. The owner (Lorenzo) wants publishing to be fully automatic.

## Who it is for
International and Erasmus students in Rome (and people about to move there). Everything in **English**: simple words, short lines, emojis. Reference style: @romesomuch (viral, student-focused, useful).
Goal: give real value (what to do, see, eat, how life works in Rome), then push people to the link in bio (Erasmus Rome community WhatsApp + rooms).

## Schedule (2 posts a week, published 18:00 Rome time)
- **Tuesday = City guide.** One evergreen topic per week. Rotate and never repeat a topic used in the last 8 weeks (check `rome/posts/*/post.json` → `topic`). Topics:
  free things to do · cheap eats under €10 · hidden spots / secret views · best study spots & libraries · day trips by train from Rome · neighbourhoods for students (Trastevere, San Lorenzo, Pigneto, Testaccio…) · Roman food you must try · how to use public transport (ATAC, metro, tickets) · aperitivo spots · markets · parks & sunset spots · museums with student discounts.
- **Friday = This weekend in Rome.** 4–6 real public events for Friday–Sunday of that week (concerts, markets, festivals, free museum days, Erasmus/international meetups). Search Meetup (Rome), Luma, Eventbrite, turismoroma.it, wantedinrome.com, romeing.it, the city's museum sites. Every event needs date, place, price (or "free") from the organiser's own page. No event without a verified date this weekend.
- **First Tuesday of a month:** replace (January 2027 is already done: `rome/posts/2027-01-january`, published 28 Dec → on 5 Jan do a normal city guide) the city guide with "Rome in <Month>" (free museum Sunday, holidays, big exhibitions, practical info), like `rome/posts/2027-01-january`.
- If `rome/posts/<today>-*` already exists with `caption.ready` + slides, it was pre-approved by the owner: just publish it. If it has `caption.txt`, it is already out: skip.

## Facts (most important rule)
- Never invent anything. Every date, price, opening time, address must come from a source you opened this week. Write them all in `sources.md` (one URL per fact).
- Prefer official sources (museum, city, organiser). If a price is not confirmed by a source from the last 12 months, write no price.
- Give **more info, not less**: on every slide explain *why* (why it's free, what it is, when to go, how to get there). 2–3 short lines per slide.

## Design (Canva)
- Format: Instagram portrait carousel 1080×1350, 6–8 slides: cover (big hook with a number, e.g. "6 free things…") → one slide per item → last slide CTA "Moving to Rome? Rooms + Erasmus community 👇 link in bio".
- Make it with the Canva connector (`create-design`, brief in English, style: bold white + sky blue #59cbff headlines, dark blue info pills, emojis). Use the January carousel `DAHdPqYsrHU` and `DAHdP2QYpUI` as references.
- Photos: rich, attractive, "Instagram" look (the owner prefers these to plain phone/Wikimedia photos). AI images are OK for food and places, BUT:
  - **No readable text, brand names, shop signs or logos inside photos** (no fake "Trapizzino" cups, fake shop signs, fake menus). If a photo has any, regenerate/replace it.
  - **No people at all** (the owner has no real Rome photos yet; AI people look fake). Food, streets, monuments, views only.
  - Don't show a famous monument that is not the one named on the slide.
- **Logo: always the real Erasmus Roma logo**, Canva asset `MAHdPu5HiF8`, 150×150 at top-right (top 16, left 913), on every slide. Canva always draws its own fake logo: delete it (circle + any "Erasmus Roma" text) and put the real one. Check every slide thumbnail before export.
- Text must be readable: white bold on dark overlay/pill, min 32 px, nothing cut or overlapping. Look at every thumbnail.

## Caption
```
<Hook with number + emoji> (student edition)

<1 line: why save this> 📌

<emoji> <item 1: what + the key info/why>
... one line per slide item ...

Moving to Rome? 🏠 Rooms + our Erasmus Rome community: link in bio

Times and prices can change: check the official site before you go.

Send this to your Erasmus group 📲

#erasmusrome #erasmusroma #rome #roma #studyabroad #exchangestudent #erasmus + 1–2 topic tags
```
No @handles in the caption.

## Publishing steps (same pipeline as the other accounts)
1. Folder `rome/posts/<publish date YYYY-MM-DD>-<slug>/` with `post.json` (`{"date","topic","canva_design_id","items":[...]}`), `caption.ready`, `sources.md`.
2. Export the Canva design as JPG (quality 92, 1080×1350). Write `fetch.txt` in the folder, one line per slide: `slide_01.jpg <url>` … Commit + push. The "Fetch slide images" Action downloads them and commits (wait ~1 min, `git pull`, check all slides exist and are 1080×1350 JPEGs).
3. `git mv caption.ready caption.txt`, commit "Erasmus Roma: <title>", push to main → "Publish weekly carousel" Action publishes to @erasmusexchangerome.
4. Check the Action run (`gh api repos/lorenzofedez/esl-instagram/actions/runs?per_page=3`). Report.

## When NOT to publish
If facts can't be verified, a slide still has a fake logo / brand text, or an Action fails: do not publish, keep `caption.ready`, and report clearly what is missing. Never push a broken post.

## Never
- Events or content from erasmusbarcelona.org, erasmusbarcelona.com or Bluvita.
- Contacting businesses, buying anything, changing other accounts.
- Checkout/sign-up forms without 4 fields: first name, last name, email, WhatsApp number.
