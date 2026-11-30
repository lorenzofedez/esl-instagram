# esl-instagram
Weekly "your week in barcelona" carousel for @exchangestudentlife_bcn.

- `posts/<week>/` slides (JPEG, 1080x1350) + `caption.txt`
- `publish.py` publishes a post folder via the Instagram Graph API (dry run by default)
- Actions → "Publish weekly carousel" → Run workflow (tick *publish* to really post)
- Secret needed: `IG_ACCESS_TOKEN` (system user esl-autopublisher)
