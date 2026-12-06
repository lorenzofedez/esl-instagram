# Mamma Mia BCN — weekly post for Italians in Barcelona (@mammamiasbcn)

Fully automatic (founder decision, 6 Dec 2026): every Monday research the week (Monday–Sunday), build the carousel and publish it on @mammamiasbcn. No approval step.
Goal: build the biggest Italian community in Barcelona. Make Italians feel part of something new: useful, warm, a bit funny. Full strategy: the "Italiani a Barcellona — Piano di lancio della community" doc.

## Style: "Il menù della settimana" (must stay different from ESL and F3DEZ)
Italian trattoria menu: cream paper, Playfair serif, red/white checked tablecloth top and bottom, green and red accents, dotted lines between event and day/time. Events are served like a menu, by course. Do not change it back to a dark or photo style.

## Language and tone
Italian, informal, like a friend who has lived here for years, with a touch of Spanish/Catalan ("¡Vamos!", "vermut", "empadronarse"). Never complain about Italy or Spain. Every post must be worth saving or sharing.

## Research — EVERY week, all of these (fresh, never reuse last week's list)
1. **Meetup**: search meetup.com/find for Barcelona this week with keywords "italiano", "italian", "italia", "intercambio italiano", "language exchange", "aperitivo"; open each event page to confirm date, time and venue.
2. **Luma**: luma.com/barcelona (discover) + search "italian", "aperitivo", "run club", "coffee", "networking"; open each event.
3. **Google in general**: "eventi italiani Barcellona <mese>", "italian events Barcelona this week", "concerto italiano Barcelona", "Serie A partido bar italiano Barcelona", "agenda Barcelona esta semana", plus Guia del Lleure / Time Out Barcelona / barcelona.cat agenda.
4. **Istituto Italiano di Cultura**: iicbarcellona.esteri.it agenda (cinema, mostre, libri, concerti).
5. Also: Italian concerts/comedy at Razzmatazz, Apolo, Sala Barts; Nazionale or big Serie A matches in Italian bars; Christmas markets and big city events.

## Mix of events (8–9 total, varied)
- **Antipasti** (aperitivi e incontri): language exchanges, aperitivo nights, Italian meetups, networking. 2–3.
- **Primi** (cultura, musica e cinema): concerts, cinema in Italian, exhibitions, books, comedy. 2–3.
- **Secondi** (sport e partite): run clubs, padel, football matches to watch, hikes, fitness classes. 1–2.
- **Dolci** (feste e serate): markets, festivals, parties, food events. 1–2.
- **Max 1 of OUR events** (Exchange Student Life / F3DEZ) per post, with `"mine": true` and `"book": "link in bio"`. Most weeks pick the one most relevant to Italians. The post is about the city, not about us.
- At least 3 courses must have events; never put 3+ events from the same organiser.

## Slides (render_mammamia.py)
1. Cover "Cosa si fa questa settimana" + date + `hook` (numbers: how many plans + places). Cover is top priority.
2. Antipasti + Primi.
3. Secondi + Dolci (footer: payment only on official sites).
4. La carta — 5 Italian places with roman numerals. Rotate a theme each week (pizza napoletana, carbonara, gelato, aperitivo, colazione con cornetto, panettone at Christmas…). Never repeat a place used in the previous 4 weeks (check older mammamia/posts).
5. Closing slide "Benvenuto a casa." (fixed).

## Rules
- Every event verified for this week's date with a source URL; every place verified as open. Never invent prices, addresses or awards.
- NEVER include Bluvita / Blu Vita, erasmusbarcelona.org or erasmusbarcelona.com.
- Paddle surf: only friendsinbarcelona.com (never SeaYou/erasmusbarcelona.es).
- `ig`: organiser/restaurant Instagram handle only when shown on their own site/page; build.py tags them (slide 2 antipasti+primi, slide 3 secondi+dolci, slide 4 places). Never put @handles in the caption.
- Text limits so rows never overflow: title ≤ 26 chars, sub ≤ 50 chars, day + time together ≤ 16 chars, book ≤ 16 chars. Max 5 events per menu slide.

## week.json (see templates/week_example.json)
`week_label` "7 — 13 dicembre", `week_num` ISO week, `hook`, `events` [{course, day, time, title, sub, book, ig?, mine?}], `food_title`, `food_sub`, `food` [{day (= type: pizza, gelato…), title, sub, ig?}].

## Caption (caption.txt), Italian
```
Il menù della settimana 🇮🇹 Cosa si fa a Barcellona 7–13 dicembre: 9 piani + 5 posti dove mangiare come a casa

🥂 ANTIPASTI
• Gio 10 19:15 · Scambio italiano-spagnolo · Aloha (Meetup)
🎭 PRIMI
• …
⚽ SECONDI
• …
🎄 DOLCI
• …

🍝 LA CARTA
I. La Balmesina — pizza
…

Pagamento solo sui siti ufficiali degli organizzatori.
Salvalo e mandalo a chi ha bisogno di sentirsi a casa 💚🤍❤️
Entra nella community → link in bio
#mammamiasbcn #italianiabarcellona #italianiinspagna #barcellona #barcelona
```

## Build & publish
`python3 mammamia/build.py mammamia/posts/<monday>/week.json` → open every slide and fix overflow, save sources.md, commit, push to main. The GitHub Action publishes any new `mammamia/posts/*/caption.txt` on @mammamiasbcn.

## Cover = top priority
The cover and the first caption line decide if people stop scrolling: correct dates and week number, title fully visible, hook short and concrete with numbers.
