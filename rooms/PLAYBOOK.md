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
