# Rooms → Instagram Stories (automatic)

Flow: landlord fills Tally form VpJk2l → row in Google Sheet "Rooms" (status "To verify")
→ team does a 2-min WhatsApp video call → sets status "Verified"
→ scheduled task writes rooms/<submissionId>/room.json → GitHub Action renders + publishes the Story.

Rules
- Only rooms whose landlord answered **Yes** to "Social media" are ever published.
- Never publish address, landlord name, phone or email. Story shows: city, neighbourhood, type, rent, bills, available from, min stay.
- One Story per room, once. posted.json in the folder = already posted (never repost).
- City → account: Barcelona @barcelonarentroom · Girona @erasmus_girona · Tarragona @erasmus_tarragona · Rome @erasmusexchangerome · Lleida: no account yet (skip).
- Status "Rented" or "Rejected" → never published; Rented rooms drop out of the weekly carousel.

room.json fields: city, area, type (room|apartment|residence), rent, bills (included|fixed|variable),
bills_amount, available_from (YYYY-MM-DD), min_stay, handle, photo_url (first landlord photo, Tally file URL).

## How the team uses it (day to day)
1. A landlord fills in the Tally form → the room appears in the Housing panel ("Alloggi") as "Da controllare".
2. Team does a short WhatsApp video call with the landlord and checks the room.
3. If OK: set **Stato = Approvata**. Make sure **Foto principale** (or Foto) has a photo link.
4. Within 2 hours the Story goes out on the city account with the "✅ Verified" badge, and **Pubblicato su IG** is filled in by itself.
   Girona (@erasmus_girona), Barcelona (@barcelonarentroom) and Tarragona (@erasmus_tarragona) also get a feed post (4:5 image + caption).
- Only rooms with OK social = "Sì" are posted. Address, name, phone and email are never posted.
- Nothing posted? Check: Stato is exactly "Approvata", OK social is "Sì", there is a photo link, the city is Barcelona/Girona/Tarragona/Rome.
- Logs: GitHub → Actions → "Publish room stories".
