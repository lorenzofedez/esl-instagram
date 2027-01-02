# F3DEZ GUESTLIST nightlife posts (@barcelonanightlife_f3dez)

## Look (Lorenzo, 28 Dec 2026, 22:08: this replaces every earlier note of that day)
Lorenzo likes the original "PASS" slides because they show all the info, and wants continuous change so the page never feels monotonous or boring. So: the info never shrinks, the look moves with every post.
- Always the same: PASS slides of render_f3dez_night.py (photo, big day, club, party name, age, girls VIP, price, hour), then "How to get in" and the flyer. Fill in every field you can verify.
- Changes at every post (build.py checks it):
  - "cover.style": "low" (big stacked title low on a bright club photo), "full" (title from the top on a dimmed photo), "polaroid" (light, chrome logo, 3 photos) or "polaroid-dark". Polaroid covers use "cover_photos" (3), "range_short", "cover_kicker", "cover_footer". Use all four in turn.
  - "theme": "violet", "orchid" or "black": the same F3DEZ purple in another shade.
  - cover photo, title words and arrangement, and the photos of the nights.
- Now and then add 1-2 real photos after the cover: "photo_slides": [{"photo", "focus"}]. Not in every post. Max 10 slides in all.
- New ideas inside these limits are welcome. A change to the PASS slides themselves: show Lorenzo first.
- Cover rules: natural warm photos, nothing cold, no filter over people, no white box behind the logo. Logo only logo_guestlist.png.
- Never use again: photo, paper, album, spot layouts; Campagna, Copertina, Orario; the club and night slides of render_v2.py.

## Data sources (never guess, never copy last week)
- Shôko: ONLY Notikumi https://www.notikumi.com/channel/lorenzo-fedez-list-shoko-barcelona — check every event (guest list €0 "free until 1:00h" Wed, Thu + Sun; never Mon or Tue, see below; Fri/Sat paid, cheapest ticket + drink).
- Other clubs: friendsinbarcelona.com/nightlife — OPEN EVERY EVENT PAGE (/event-details/...): the condition is written there ("Free entry before 1:00 with the F3DEZ list", Noxe "before 1:30"). The list page alone does not show it. If a night of the week is not on the site yet, use the founder's weekly rules below and say so in the run report. Fourvenues (fourvenues.com/it/fedez) is behind a bot check.
- Entry wording: FREE + time, or price. Never "LIST".

## Founder's weekly rules (8 Dec 2026)
- Ages: W Hotel/Noxe 21+ (always "sign up · link in bio"), Sutton Fri & Sat 23+, everything else 18+.
- NEVER put Shôko on a Monday or Tuesday, in slides, caption or cover, even when Notikumi shows a free list (Lorenzo, 2 Jan 2027). check_prices.py blocks it.
- Mon: Opium free till 1:00 (girls VIP), W Hotel Noxe.
- Tue: Opium dinner free for girls, then entry till 1:00 (girls VIP); Noxe.
- Wed: Sutton free till 1:00 (was 1:30), Shôko + Opium free till 1:00 — girls VIP at all three.
- Thu: Sutton, Shôko, Twenties, Downtown, KU (ex Pacha) free till 1:00 — girls VIP in all.
- Fri & Sat: Downtown, Sutton (23+), Twenties, KU free till 1:00 + girls VIP; Shôko paid (ticket + drink, link in bio). Downtown Fri/Sat = top priority.
- Sun: Velissima tardeo free from 19:00; Opium free dinner then entry till 1:00; Shôko free till 1:00 (girls VIP).
- Priorities: Shôko, Sutton, Velissima, Opium dinners (Tue + Sun), Twenties, Downtown.
- Entry: info + promoters in the broadcast channel F3DEZ GUESTLIST; at the door show the F3DEZ flyer.
- Daytime (caption only): run club Tue 18:00 Maka Maka, morning run Wed 8:00 La Cala, Pilates & Yoga weekly, Salsa & Bachata weekly, sunrise paddle surf daily 6:00, trips weekends; tag @f3dezbarcelona + @erasmusexchangebarcelona.
- Photos: only from E:\Erasmus Barcelona\F3DEZ BEST FOTOS (singles + big crowds, sharp, no Halloween costumes / day events).

## Automatic posts (Mon, Thu, Sat, start 18:11 Madrid, no approval step)
Folder: f3deznight/posts/<today YYYY-MM-DD>/ with week.json, caption.txt, sources.md. If it already has caption.txt, stop.
Start from templates/pass_example.json (never reuse its prices).
- Mon, the week: one PASS slide per night, Monday to Sunday.
- Thu, the weekend: Fri, Sat, Sun. The weekend always starts from Friday (Lorenzo, 24 Dec 2026), special nights included.
- Sat, the next special night of the coming 10 days (Reyes, Carnival, Sant Joan, bank-holiday eves...) with the nights around it, or the strongest normal nights of the coming week.

### Cover and photos
- build.py stops a post with the previous cover photo, title, cover style or theme, or with a photo used twice. Change the post, not the check.
- Cover title: 3-5 words on 3-4 lines, said like a person, true for that post. Check that no line covers a face and none runs into the logo. templates/crops.json has tested cover crops.
- PASS photo: "photo" plus "focus" (vertical position, "50%" is the middle). Faces above the day title.
- Real event photos only, sharp, faces visible, people looking good. Best: 0175 0511 0623 0698 0772 0808 2383 2403 2954 5551 5560 5566 5578 5595 5603 5623 8321 8681. Avoid 0090 0300 0345 5470 5500 5530 5588. Never put a photo that shows one club's name on a night without that club (Sutton: 0511 2403 5603, Opium: 8681), and never say a photo is from a date or club you do not know.
- Captions: change the opening, the order and the length each time. Always say how to get in. Put in the caption any club that did not fit on a slide.

### Reading the events
friendsinbarcelona.com/nightlife shows only the first 18 events, so read them all with the Wix connector (read only, never change the site):
ExecuteWixAPI, siteId 62e36de2-d950-4707-a658-a76ce466795a, POST https://www.wixapis.com/events/v3/events/query, body {"query":{"paging":{"limit":100,"offset":N}},"fields":["DETAILS","TEXTS"]}. Page until fewer than 100 come back, then filter by dateAndTimeSettings.startDate in code (UTC). shortDescription holds the entry rule; description says "Girls: free VIP" when it applies (it can come back empty: then use the founder's rules). Without the connector, open the event pages with WebFetch.
- This site gives names, times and links, NOT prices: its "Free entry before 1:00" text is the same on almost every page and was wrong for Christmas 2026.

### Prices: the two links plus Lorenzo's answers (Lorenzo, 23 and 24 Dec 2026)
- Open the club page on Fourvenues, then the page of that exact night, one page at a time (the fetch limit is low; retry once): https://site.fourvenues.com/es/fedez@sutton-barcelona , @downtown-barcelona , @twenties-barcelona , @ku-barcelona , @opium-barcelona. Read every ticket and every list: price, hours, age, sold out.
- Write FREE only when that night has a free list on Fourvenues or answers.json says so. Use its hour and its age (e.g. Downtown Fri/Sat list is 21+). Ticket only: "FROM €X". Sold out, unclear or unreadable: leave the night out and tell Lorenzo.
- Shôko: only https://www.notikumi.com/channel/lorenzo-fedez-list-shoko-barcelona and its event pages. Prices load inside a frame, so WebFetch does not show them: open the event page with Playwright, wait 7 seconds and read the checkout.notikumi.com frame. If the price still cannot be read, write "TICKETS" / "price at the link in bio", never a price or "free" from another page.
- Clubs on neither link (W Hotel · Noxe, Velissima): leave them out. Where friendsinbarcelona.com says something else, the two links win.
- The founder's weekly rules never prove that a night is free. Lorenzo's own message about a night wins over every page.
- Sutton, Downtown, Twenties and KU are normally free with the F3DEZ flyer, weekdays and weekends, by internal agreement (Lorenzo, 24 Dec 2026). Fourvenues is sometimes wrong about them. If it shows a free list for the night: use it, do not ask. If it shows tickets only, sold out or anything odd: ask Lorenzo about that night ("Fourvenues says €20: really paid, or free with us?"), all odd nights in one short message, days ahead. Save the reply in f3deznight/answers.json with the exact words; it wins over the page. No reply by publishing time: leave that club out of that night and publish the rest.
- New Year's Eve, Halloween and similar big parties count as paid. 31 December 2026: he said there are no exceptions, every club is paid.
- Free hours: Sutton until 1:00, Wednesdays included (Lorenzo, 23 Dec 2026). KU until 00:30 with the flyer (Lorenzo, 24 Dec 2026), even when Fourvenues shows a later time.
- KU is almost always free with the flyer. On a normal KU night without a free list on Fourvenues, do not ask: add it to answers.json with his words of 24 Dec. Ask only about big guest nights (e.g. Marco Carola, €50) or special dates.
- Special nights (24, 25 Dec, 1 and 5 Jan, 23 Jun...) follow the same rules. Never ask about a night where the link already matches what Lorenzo said.
- For each day write "iso"; for each venue "source", "source_says", "checked" and "free_list" (true/false). check_prices.py stops the build and the publishing when something is missing or does not match. Never weaken or skip it to get a post out.
- Skip cancelled or sold-out nights, +16 nights, and paid nights with no price shown (Shôko excepted, see above).

### Building
- Night with no free entry at all: "last_slide": "tickets" with "ticket_title", "ticket_steps", "ticket_note". The flyer slide would send people to the door without a ticket.
- Max 5 venues per night slide. A sixth goes in the caption. With 5 venues leave "top" false.
- Prices: "FROM €15" when the page says "from".
- 2 to 10 slides. Prefer photos not used in the previous post.
- In a new container: pip install playwright pillow. Look at every slide before pushing.
- Push to main publishes the post. Check the "Publish weekly carousel" run log for "PUBLISHED: <link>". After a failure, do not push again blindly.
