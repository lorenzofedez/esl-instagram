# Mamma Mia BCN — weekly post for Italians in Barcelona (@mammamiasbcn)

Fully automatic (founder decision, 6 Dec 2026): every Monday research the week (Monday–Sunday), build the carousel and publish it on @mammamiasbcn. No approval step.
Goal: build the biggest Italian community in Barcelona — but the page is FOR EVERYONE (Italians, Spanish, internationals) who likes Italian food, events and vibe; never write as if only Italians are welcome. Spanish-language videos/posts will be added too. Make Italians feel part of something new: useful, warm, a bit funny. Full strategy: the "Italiani a Barcellona — Piano di lancio della community" doc.

## Style: "Mamma mias, che settimana!" (founder choice, 6 Dec 2026 — keep it every Monday)
Bold tricolore: tilted Italian flag band on the cover, big Anton type, slides alternate green / cream / red, yellow day tags. Same look every week so people recognise it in the feed. Do not switch styles.

## Language and tone
Slides in Italian (simple words, so Spanish speakers understand too) with a touch of Spanish/Catalan. Caption: Italian, then one short Spanish summary line ("🇪🇸 Esta semana en Barcelona: …"). Informal, like a friend who has lived here for years, with a touch of Spanish/Catalan ("¡Vamos!", "vermut", "empadronarse"). Never complain about Italy or Spain. Every post must be worth saving or sharing.

## Research — EVERY week, all of these (fresh, never reuse last week's list)
1. **Meetup**: search meetup.com/find for Barcelona this week with keywords "italiano", "italian", "italia", "intercambio italiano", "language exchange", "aperitivo"; open each event page to confirm date, time and venue.
2. **Luma**: luma.com/barcelona (discover) + search "italian", "aperitivo", "run club", "coffee", "networking"; open each event.
3. **Google in general**: "eventi italiani Barcellona <mese>", "italian events Barcelona this week", "concerto italiano Barcelona", "Serie A partido bar italiano Barcelona", "agenda Barcelona esta semana", plus Guia del Lleure / Time Out Barcelona / barcelona.cat agenda.
4. **Istituto Italiano di Cultura**: iicbarcellona.esteri.it agenda (cinema, mostre, libri, concerti).
5. Also: Italian concerts/comedy at Razzmatazz, Apolo, Sala Barts; Nazionale or big Serie A matches in Italian bars; Christmas markets and big city events.

## Categories (founder request, 6 Dec 2026) — `course` field
One slide per category, 2–5 events each (slides with 4+ events switch to a compact layout automatically), all verified for this week:
- `social`: language exchanges, aperitivo nights, Italian meetups, coffee/networking events.
- `sport`: run clubs, padel, fitness classes, big matches to watch or attend (Barça, Champions, Nazionale/Serie A screenings in Italian bars).
- `nightlife`: 4–5 events, a MIX of ours and external (the fixed note at the bottom already sends people to all F3DEZ nights):
  - OURS (`"mine": true`, `"book": "F3DEZ list"`, from friendsinbarcelona.com/nightlife): EVERY week the Sunday route — **Tardeo all'italiana at Velissima** (Sunday predrink, time "tardeo") and the **free Sunday dinner at Opium** for everyone with the F3DEZ list (time "cena"); Opium's TUESDAY free dinner is for girls only (party free for everyone) — write it that way if you add it — plus ONE strongest night at **Sutton or Shôko** (they pay us best; alternate week by week).
  - **Venue rules (Lorenzo, 2 Jan 2027) — always apply:** NEVER post Shôko on Monday or Tuesday (any channel), so the Shôko night must be Wed, Thu or Sun (free till 1:00) or a paid Fri/Sat/concert night with "biglietto". Sutton: Wed–Sat, free till 1:00 (not 1:30), Fri/Sat 23+. Opium Sunday dinner: queue 21:30–21:45, dinner 22:00, stay till 1:00. Velissima every Sunday (start time unconfirmed: keep "tardeo"). New Year's Eve, concerts and guest artists are PAID: never "gratis con lista". Never invent prices, ages or times; if a rule says "non so", leave it out. Full rules: project memory nightlife-venue-rules.md.
  - EXTERNAL (2 events): concerts and club nights found on Google / Resident Advisor (ra.co) / Razzmatazz, Apolo, Input, Sala Barts agendas — prefer Italian artists, big names, different genres. Use the organiser's site as `book`.
  - Never invent times: use "notte", "tardeo", "cena", "live" when no start time is stated.
- `creative`: Italian cinema, exhibitions, books, theatre, markets, workshops.
- "Mangia come a casa" (5 Italian places) comes first, right after the cover.
- **Our events ARE included** (founder, 6 Dec 2026), marked `"mine": true`, `"book": "link in bio"`, `"ig": "f3dezbarcelona"` (or the right own account):
  - Sport: ALWAYS the Tuesday F3DEZ run club (Run club + HIIT, 18:00, Maka Maka, Barceloneta, free) — it runs every week; confirm on friendsinbarcelona.com / f3dez PLAYBOOK if the time changed. Add other F3DEZ sport sessions of the week (HYROX, morning run…) when they exist.
  - Nightlife: add our F3DEZ nights of the week from friendsinbarcelona.com (F3DEZ Nightlife). The nightlife slide always carries the fixed note "Tutte le serate della settimana → F3DEZ Nightlife su friendsinbarcelona.com".
  - Keep external city events in every category too (at least half of each slide), so the page stays useful for all Italians.
- Never 3+ events from the same organiser/venue in one category if alternatives exist.

## Slides (render_mammamia.py)
1. Cover "MAMMA MIAS, CHE SETTIMANA!" + date + `hook` (numbers: how many plans + places). Cover is top priority.
2. Mangia come a casa — 5 Italian places, numbered 01–05. Rotate a theme each week (pizza napoletana, carbonara, gelato, aperitivo, colazione con cornetto, panettone at Christmas…). Never repeat a place used in the previous 4 weeks (check older mammamia/posts).
3–6. Sport (red) · Nightlife (F3DEZ black/violet/lilac, with the F3DEZ Nightlife note) · Creative (green) · Social (cream). Empty categories are skipped. Order events by date inside each slide.
7. Closing slide "Benvenuto a casa." (fixed).

## Rules
- Every event verified for this week's date with a source URL; every place verified as open. Never invent prices, addresses or awards.
- NEVER include Bluvita / Blu Vita, erasmusbarcelona.org or erasmusbarcelona.com.
- Paddle surf: only friendsinbarcelona.com (never SeaYou/erasmusbarcelona.es).
- **Tag EVERY restaurant (founder: fundamental).** Each of the 5 places must have its `ig` handle. Verify it by opening https://www.instagram.com/<handle>/ (the page title must show the restaurant's name) or from the restaurant's own website / Guía Repsol / Time Out. If a place has no verifiable Instagram account, replace it with another place that has one. Known handles: La Balmesina @la_balmesina, Sartoria Panatieri @sartoriapanatieri, Xemei @xemeibcn, A33 @a33bcn, Le Cucine Mandarosso @lecucinemandarosso.
- Events: add `ig` for organisers/venues when verifiable the same way (our F3DEZ events: f3dezbarcelona). build.py tags everything on the slide where it appears (max 20 tags per slide). Never put @handles in the caption.
- Text limits so rows never overflow: title ≤ 24 chars, sub ≤ 48 chars, day ≤ 7 chars ("Gio 10", "Fino 13"), time ≤ 6 chars, book ≤ 14 chars. Max 5 events per menu slide.

## week.json (see templates/week_example.json)
`week_label` "7 — 13 dicembre", `week_num` ISO week, `hook`, `events` [{course, day, time, title, sub, book, ig?, mine?}], `food_title`, `food_sub`, `food` [{day (= type: pizza, gelato…), title, sub, ig?}].

## Caption (caption.txt)
```
Mamma mias, che settimana! 🇮🇹 Cosa si fa a Barcellona 7–13 dicembre: 14 piani + 5 posti dove mangiare come a casa

🍝 MANGIA COME A CASA
1. La Balmesina — pizza
…
⚽ SPORT
• Mar 8 18:00 · Run club + HIIT · Maka Maka (link in bio)
…
🌙 NIGHTLIFE
• Gio 10 · Lonuestro · Twenties — reggaeton (F3DEZ list)
…
Tutte le serate: F3DEZ Nightlife su friendsinbarcelona.com
🎨 CREATIVE
• …
🥂 SOCIAL
• …

🇪🇸 Esta semana en Barcelona: comida italiana de verdad, deporte, fiestas y planes para todos.
Pagamento solo sui siti ufficiali degli organizzatori.
Salvalo e mandalo a chi deve uscire questa settimana 💚🤍❤️
Entra nella community → link in bio
#mammamiasbcn #italianiabarcellona #barcellona #barcelona #planesbarcelona #comidaitaliana
```

## Build & publish
`python3 mammamia/build.py mammamia/posts/<monday>/week.json` → open every slide and fix overflow, save sources.md, commit, push to main. The GitHub Action publishes any new `mammamia/posts/*/caption.txt` on @mammamiasbcn.

## Cover = top priority
The cover and the first caption line decide if people stop scrolling: correct dates and week number, title fully visible, hook short and concrete with numbers.
