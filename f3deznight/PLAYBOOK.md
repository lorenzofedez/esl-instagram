# F3DEZ GUESTLIST nightlife posts (@barcelonanightlife_f3dez)

Status (21 Dec 2026): style approved, account connected, automatic since 21 Dec 2026 (see "Automatic posts").

## Style (approved)
Cover: light iridescent, chrome F3DEZ logo, date pill, 3 polaroids. Day slides: dark "F3DEZ PASS" ticket, photo on top with day name in solid white (Anton) + date in lilac on the photo, small logo top-left, "PASS 0X/07". One accent colour only (lilac #E59BFF). No gradients on text. Then: Daytime with F3DEZ, How to get in (3 steps), flyer "YOU ARE ON THE F3DEZ GUESTLIST". Logo file = logo.png (AI-upscaled, clean alpha).

## Data sources (never guess, never copy last week)
- Shôko: ONLY Notikumi https://www.notikumi.com/channel/lorenzo-fedez-list-shoko-barcelona — check every event (guest list €0 "free until 1:00h" Mon–Thu + Sun; Fri/Sat paid, cheapest ticket + drink).
- Other clubs: friendsinbarcelona.com/nightlife — OPEN EVERY EVENT PAGE (/event-details/...): the condition is written there ("Free entry before 1:00 with the F3DEZ list", Noxe "before 1:30"). The list page alone does not show it. If a night of the week is not on the site yet, use the founder's weekly rules below and say so in the run report. Fourvenues (fourvenues.com/it/fedez) is behind a bot check.
- Entry wording: FREE + time, or price. Never "LIST".

## Founder's weekly rules (8 Dec 2026)
- Ages: W Hotel/Noxe 21+ (always "sign up · link in bio"), Sutton Fri & Sat 23+, everything else 18+.
- Mon: Shôko free till 1:00 (girls VIP), Opium free till 1:00 (girls VIP), W Hotel Noxe.
- Tue: Opium dinner free for girls, then entry till 1:00 (girls VIP); Shôko free till 1:00 (girls VIP); Noxe.
- Wed: Sutton free till 1:00 (was 1:30), Shôko + Opium free till 1:00 — girls VIP at all three.
- Thu: Sutton, Shôko, Twenties, Downtown, KU (ex Pacha) free till 1:00 — girls VIP in all.
- Fri & Sat: Downtown, Sutton (23+), Twenties, KU free till 1:00 + girls VIP; Shôko paid (ticket + drink, link in bio). Downtown Fri/Sat = top priority.
- Sun: Velissima tardeo free from 19:00; Opium free dinner then entry till 1:00; Shôko free till 1:00 (girls VIP).
- Priorities: Shôko, Sutton, Velissima, Opium dinners (Tue + Sun), Twenties, Downtown.
- Entry: info + promoters in the broadcast channel F3DEZ GUESTLIST; at the door show the F3DEZ flyer.
- Daytime slide: run club Tue 18:00 Maka Maka, morning run Wed 8:00 La Cala, Pilates & Yoga weekly, Salsa & Bachata weekly, sunrise paddle surf daily 6:00, trips weekends; tag @f3dezbarcelona + @erasmusexchangebarcelona.
- Photos: only from E:\Erasmus Barcelona\F3DEZ BEST FOTOS (singles + big crowds, sharp, no Halloween costumes / day events).

## Automatic posts (Mon, Thu, Sat, start 18:11 Madrid, no approval step)
Folder: f3deznight/posts/<today YYYY-MM-DD>/ with week.json, caption.txt, sources.md. If it already has caption.txt, stop.
- Mon "This week": one slide per night, Monday to Sunday.
- Thu "Weekend": Fri, Sat, Sun in more depth (cover_kicker "weekend guestlist"). Different photos and hook from Monday's post.
- Sat: the next holiday or special nights in the coming 10 days (New Year's Eve, Reyes, Carnival, Sant Joan, bank-holiday eves...), one slide per night. No special nights: a guide with 3–4 themed slides for the coming week (e.g. DINNERS, GIRLS VIP, 21+, TARDEO), one theme per slide in "day" (max 9 letters) and "date" as subtitle.

### Reading the events
friendsinbarcelona.com/nightlife shows only the first 18 events, so read them all with the Wix connector (read only, never change the site):
ExecuteWixAPI, siteId 62e36de2-d950-4707-a658-a76ce466795a, POST https://www.wixapis.com/events/v3/events/query, body {"query":{"paging":{"limit":100,"offset":N}},"fields":["DETAILS","TEXTS"]}. Page until fewer than 100 come back, then filter by dateAndTimeSettings.startDate in code (UTC). shortDescription holds the entry rule; description says "Girls: free VIP" when it applies (it can come back empty: then use the founder's rules). Without the connector, open the event pages with WebFetch.
- This site gives names, times and links, NOT prices: its "Free entry before 1:00" text is the same on almost every page and was wrong for Christmas 2026.

### Prices: Fourvenues first (Lorenzo, 23 Dec 2026, after free nights were posted that were not free)
- Open the club page on Fourvenues, then the page of that exact night, one page at a time (the fetch limit is low; retry once): https://site.fourvenues.com/es/fedez@sutton-barcelona , @downtown-barcelona , @twenties-barcelona , @ku-barcelona , @opium-barcelona. Read every ticket and every list: price, hours, age, sold out.
- Write FREE only when that night has a free list on Fourvenues or Lorenzo said so for that night. Use its hour and its age (e.g. Downtown Fri/Sat list is 21+). Ticket only: "FROM €X". Sold out, unclear or unreadable: leave the night out and tell Lorenzo.
- Shôko and W Hotel are not on Fourvenues: use the pages listed in f3deznight/check_prices.py.
- The founder's weekly rules never prove that a night is free. Lorenzo's own message about a night wins over every page.
- Sutton: the guest list is free until 1:00 (Lorenzo, 23 Dec 2026), Wednesdays included.
- Important nights (24, 25, 31 Dec, 1 and 5 Jan, 23 Jun, 31 Oct, plus Carnival and similar: set "important": true): ask Lorenzo free or paid for each club before publishing. On every run look 8 days ahead; if there is an important night he has not answered about, send one short list (date, club, what Fourvenues says, free or paid?). No answer: that night is not published.
- For each day write "iso"; for each venue "source", "source_says", "checked", "free_list" (true/false) and, when he answered, "confirmed" with his exact words. Never write "confirmed" yourself from a guess. check_prices.py stops the build and the publishing when something is missing or does not match. Never weaken or skip it to get a post out.
- Skip cancelled or sold-out nights, +16 nights, and paid nights with no price shown.

### Building
- Max 5 venues per slide. With 5 venues only one "top": true, or the bottom bar is cut.
- Prices: "FROM €15" when the page says "from".
- 2 to 10 slides. Rotate photos: not the same cover or day photos as the last two posts.
- "daytime" slide only with sessions confirmed for that week (see the latest f3dez/posts/*/sources.md).
- In a new container: pip install playwright pillow. Look at every slide before pushing.
- Push to main publishes the post. Check the "Publish weekly carousel" run log for "PUBLISHED: <link>". After a failure, do not push again blindly.
