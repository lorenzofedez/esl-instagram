# ESL carousels ("the ESL line")

Educational and community carousels for @exchangestudentlife_bcn. They run next to the weekly events guide (`posts/<monday>`), which is separate.

## Make a new one
1. Copy `template.json` to `decks/<date>-<topic>.json` and change the texts and photos.
2. `pip install playwright python-pptx`, then `python3 carousels/render.py carousels/decks/<name>.json posts/<name>`.
3. Look at every slide. The script stops if a text does not fit.
4. Add `caption.ready` (the caption) and `sources.md` (where each price, time and rule comes from) in `posts/<name>`.
5. Editable file for Canva or PowerPoint: `python3 carousels/render.py --pptx out.pptx carousels/decks/<name>.json`. The font is Inter.

## Approve and publish
- A folder with only `caption.ready` is a draft. Nothing publishes it.
- After approval, add `publish_at.txt` with the time, for example `2027-01-07T18:00:00+01:00`, and merge to main. `scheduled-posts.yml` does the rest.
- Never add `caption.txt` by hand: on main it publishes at once.

## The system
One palette for every post: yellow #FFD84D, black #14120F, off-white #F7F3EA. Information sits on off-white, the last slide is yellow. Lilac belongs to F3DEZ, so do not use it here.
`line` in the deck sets only the topic label: `arrive` (moving to bcn), `life` (student life), `together` (do it together).

Seven slides: cover, five stops, summary. The metro line runs through all of them and the number moves right on each swipe.
Slide types: photo, photo with day and time (`when`), and drawn facts (`visual`: `chat`, `price`, `cards`, `list`).

## Rules
- Photos of people and activities are always real photos from our own events. Drawn visuals are only for facts.
- Only sharp, well-lit photos where people look good. Start with the "F3DEZ BEST FOTOS" folder. If a photo is blurred, do not publish it.
- Crop out other brands' logos. On a cover, `up` moves the photo up so that no face sits under the title.
- Do not repeat a cover photo.
- Check prices, times and rules on the official page every time. One clear action per carousel, usually link in bio.
- New city: keep the system, change the handle in `render.py`, the photos and the facts.
