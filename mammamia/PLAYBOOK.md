# Mamma Mia BCN — weekly post for Italians in Barcelona (@mammamiasbcn)

Fully automatic (founder decision, 6 Dec 2026): every Monday research the week (Monday–Sunday), build the carousel and publish it on @mammamiasbcn. No approval step.
Goal: build the biggest Italian community in Barcelona. Make Italians feel part of something new: useful, warm, a bit funny. Full strategy: the "Italiani a Barcellona — Piano di lancio della community" doc.

## Language and tone
Italian, informal, like a friend who has lived here for years, with a touch of Spanish/Catalan ("¡Vamos!", "vermut", "empadronarse"). Never complain about Italy or Spain. Every post must be worth saving or sharing.

## Slides (render_mammamia.py)
1. Cover "LA TUA SETTIMANA ITALIANA" + date + `hook` (one line: how many plans + food). Cover is top priority (see below).
2. COSA FARE — 6 rows max: Italian-themed events this week (Istituto Italiano di Cultura agenda iicbarcellona.esteri.it, Italian concerts/comedy/cinema, Serie A or Nazionale screenings in Italian bars, Italian aperitivo nights, Italian community meetups) + big Barcelona events worth it this week + max 2–3 of OUR events (Exchange Student Life / F3DEZ: run club, HYROX, trips, parties) with "book":"LINK IN BIO" and "mine":true.
3. MANGIA COME A CASA — 5 Italian places (pizzerie, trattorie, gelaterie, aperitivo bars, Italian delis/markets). Rotate a theme each week (pizza napoletana, carbonara, gelato, aperitivo, colazione con cornetto, panettone at Christmas…). Never repeat a place used in the previous 4 weeks (check older mammamia/posts). Day column = rank "01".."05", time column = the type ("pizza", "gelato"…).
4. Closing slide (fixed).

## Rules
- Every event verified for this week's date with a source URL; every place verified as open (official site, Google Maps listing or recent review). Never invent prices, addresses or awards.
- NEVER include Bluvita / Blu Vita, erasmusbarcelona.org or erasmusbarcelona.com.
- `ig`: organiser/restaurant Instagram handle only when shown on their own site/page; build.py tags them automatically (slide 2 events, slide 3 places). Never put @handles in the caption.
- Text limits so rows never wrap: title ≤ 24 chars, sub ≤ 52 chars, day ≤ 7 chars, time ≤ 9 chars, book ≤ 12 chars.

## week.json (see templates/week_example.json)
`week_label` "7 — 13 dicembre", `week_num` ISO week, `hook`, `tags` (4 words), `events` [...], `food_title`, `food_sub`, `food` [...]. Optional `cover_photo` (none for now: typographic cover).

## Caption (caption.txt), Italian
```
La tua settimana italiana a Barcellona 🇮🇹 7–13 dicembre — 6 piani + 5 posti dove mangiare come a casa

📅 COSA FARE
• Mar 8 18:00 · Run club + HIIT · Maka Maka (link in bio)
…

🍝 MANGIA COME A CASA
1. La Balmesina — pizza
…

Salvalo e mandalo a chi ha bisogno di sentirsi a casa 💚🤍❤️
Entra nella community: gruppo WhatsApp → link in bio
#mammamiasbcn #italianiabarcellona #italianiinspagna #barcellona #barcelona
```

## Build & publish
`python3 mammamia/build.py mammamia/posts/<monday>/week.json` → open every slide and fix overflow, save sources.md, commit, push to main. The GitHub Action publishes any new `mammamia/posts/*/caption.txt` on @mammamiasbcn.

## Cover = top priority
The cover and the first caption line decide if people stop scrolling: check correct dates and week number, title fully visible, hook short and concrete with numbers.
