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
- Other clubs: friendsinbarcelona.com/nightlife — OPEN EVERY EVENT PAGE (/event-details/...): the condition is written there ("Free entry before 1:00 with the F3DEZ list", Noxe "before 1:30"). The list page alone does not show it. Prices: see below.
- Entry wording: FREE + time, or price. Never "LIST".

## Venue rules (Lorenzo's list of 2 Jan 2027; replaces the weekly rules of 8 Dec)
Who is right when sources differ: 1. Lorenzo or the team, 2. the official flyer of that night, 3. Instagram stories and the channel, 4. these rules, 5. Fourvenues and Notikumi, 6. the club's site. An answer about one date is valid for that date only.
- Normal nights are free with the F3DEZ flyer even when Fourvenues shows tickets only. Concerts and guest artists usually are not: the post sends people to the ticket. An artist's name alone proves nothing, read that night's prices. Sutton is not paid just because a DJ is famous: if in doubt, ask. New Year's Eve, Halloween and the like: paid.
- Base time: free before 1:00. Some nights run to 1:30: use the time of that night. Tell people to arrive about 30 minutes before the limit.
- Age 18+, except W Hotel/Noxe 21+ and Sutton Fri and Sat 23+. VIP can have another age. Never promise VIP, bottles or late entry that is not confirmed.
- Shôko: post Wed to Sun. NEVER Mon or Tue, in slides, caption or cover, even when Notikumi shows a free list. Free Wed, Thu, Sun till 1:00 unless there is a concert; Fri, Sat and concerts paid. Notikumi only.
- Sutton: post Wed, Thu, Fri, Sat, free till 1:00, Thursday "Jolie" included (Lorenzo, 2 Jan 2027). Other days only for a confirmed special night. Smart casual or elegant.
- Opium: every day. Free Sun to Thu till 1:00 (Monday Madness may say 1:30) unless there is a concert; Fri and Sat paid unless Fourvenues has a free list. Free dinner Sunday for everyone: in line 21:30-21:45, dinner 22:00, stay inside until 1:00, with the flyer.
- Twenties: post Thu, Fri, Sat, free till 1:00. Closed Mon, Tue, Wed: only a special night that is on Fourvenues.
- Downtown: post Thu, Fri, Sat, free till 1:00. Always 18+ with our list and flyer, even when the Fourvenues list says 21+ (Lorenzo, 2 Jan 2027). Fri and Sat top priority. Closed Mon, Tue, Wed.
- KU (ex Pacha, never write "Q"): post Thu, Fri, Sat, and Mon, Tue, Sun when there is a night; Wed check Fourvenues. Free with the flyer till 00:30 even when the page shows later. Big guests paid.
- Velissima (never "Bellissima"): every Sunday, Italian Party, January included, free with the flyer, starts at 19:00 (Lorenzo, 2 Jan 2027; the site says 16:30, ignore it). On the slide: entry "FREE", until "from 19:00", source = its event page on friendsinbarcelona.com. He has not said until when it is free: give no limit.
- Carpe Diem: Friday, free with the flyer. La Biblio: Thu, Fri, Sat, free with the flyer.
- Hype, Nix, La Fira, Quartier, Otto Zutz: the flyer does NOT work, leave them out.
- Priorities: Shôko, Sutton, Velissima, Opium dinners, Twenties, Downtown.
- Sold-out nights are not posted.
- A night that starts between 00:00 and 05:59 belongs to the day before.
- NOT CONFIRMED, never state as fact: Sutton 5 January; W Hotel free till 1:00 or 1:30 (leave it out); until when Velissima is free (give no limit); Opium Tuesday girls' dinner arrival time, and whether to post it when it is not on Fourvenues (leave it out).
- Girls VIP as known since 8 Dec: Mon Opium; Tue Opium; Wed Sutton, Shôko, Opium; Thu to Sat the free clubs; Sun Shôko. Show it only on normal nights, not on special ones.
- Entry: info + promoters in the broadcast channel F3DEZ GUESTLIST; at the door show the F3DEZ flyer and say "I'm on F3DEZ guestlist".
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
ExecuteWixAPI, siteId 62e36de2-d950-4707-a658-a76ce466795a, POST https://www.wixapis.com/events/v3/events/query, body {"query":{"paging":{"limit":100,"offset":N}},"fields":["DETAILS","TEXTS"]}. Page until fewer than 100 come back, then filter by dateAndTimeSettings.startDate in code (UTC). shortDescription holds the entry rule; description says "Girls: free VIP" when it applies (it can come back empty: then use the venue rules). Without the connector, open the event pages with WebFetch.
- This site gives names, times and links, NOT prices: its "Free entry before 1:00" text is the same on almost every page and was wrong for Christmas 2026.

### Prices: the two links plus Lorenzo's answers (Lorenzo, 23 and 24 Dec 2026)
- Open the club page on Fourvenues, then the page of that exact night, one page at a time (the fetch limit is low; retry once): https://site.fourvenues.com/es/fedez@sutton-barcelona , @downtown-barcelona , @twenties-barcelona , @ku-barcelona , @opium-barcelona. Read every ticket and every list: price, hours, age, sold out.
- Write FREE when that night has a free list on Fourvenues, when answers.json says so, or on a normal night of the venue rules with no concert, guest or special party on its page ("special": false). Use the night's own hour and age. Paid: "FROM €X" with that night's price. Sold out, unclear or unreadable: leave it out and tell Lorenzo.
- Shôko: only https://www.notikumi.com/channel/lorenzo-fedez-list-shoko-barcelona and its event pages. Prices load inside a frame, so WebFetch does not show them: open the event page with Playwright, wait 7 seconds and read the checkout.notikumi.com frame. If the price still cannot be read, write "TICKETS" / "price at the link in bio", never a price or "free" from another page.
- Clubs on neither link (W Hotel · Noxe): leave them out until the open point above is settled. Velissima: see the venue rules.
- Ask Lorenzo only about what the rules do not settle: a special night or guest at a club that is normally free, or a night on another weekday with tickets only. One short message, days ahead. Save the reply in f3deznight/answers.json with the exact words. No reply by publishing time: leave that club out of that night and publish the rest.
- New Year's Eve, Halloween and similar big parties count as paid. 31 December 2026: he said there are no exceptions, every club is paid.
- Free hours: Sutton until 1:00, Wednesdays included (Lorenzo, 23 Dec 2026). KU until 00:30 with the flyer (Lorenzo, 24 Dec 2026), even when Fourvenues shows a later time.
- Special nights (24, 25 Dec, 1 and 5 Jan, 23 Jun...) follow the same rules. Never ask about a night where the link already matches what Lorenzo said.
- For each day write "iso"; for each venue "source", "source_says", "checked", "free_list" (true/false) and "special" (true for a concert, guest artist or special party). check_prices.py stops the build and the publishing when something is missing or does not match. Never weaken or skip it to get a post out.
- Skip cancelled or sold-out nights, +16 nights, and paid nights with no price shown (Shôko excepted, see above).

### Building
- Night with no free entry at all: "last_slide": "tickets" with "ticket_title", "ticket_steps", "ticket_note". The flyer slide would send people to the door without a ticket.
- Max 5 venues per night slide. A sixth goes in the caption. With 5 venues leave "top" false.
- Prices: "FROM €15" when the page says "from".
- 2 to 10 slides. Prefer photos not used in the previous post.
- In a new container: pip install playwright pillow. Look at every slide before pushing.
- Push to main publishes the post. Check the "Publish weekly carousel" run log for "PUBLISHED: <link>". After a failure, do not push again blindly.
