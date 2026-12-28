# Erasmus Roma: carousel templates (look v2, "street")

Three reusable decks. Copy one into rome/relaunch/decks/, change texts and photos, render, check every slide.

- A-useful-tips.json: useful list (moving, money, transport, documents). Mixes all slide kinds.
- B-relatable-types.json: funny / relatable ("5 types of...", "things every Erasmus does"). Example filled in.
- C-lifestyle-day.json: a day or plan in Rome ("a slow Sunday", "a cheap date"). Example filled in.

Rules
- 7 slides: cover, 5 points, summary + CTA. Never two points in a row with the same kind.
- Real photos only (Unsplash free licence), sharp, matching the point. Credits go in sources.md, not on the slide.
- Short texts: the renderer stops with an error if text overflows. Still look at every slide.
- Every fact checked on an official site the same day. No price if no current source.
- CTA: only things that exist in Rome (the Rome student community, link in bio).

Render: CHROME=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome python3 rome/relaunch/render2.py <deck.json> <outdir>
