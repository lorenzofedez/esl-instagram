# esl-instagram
Weekly "your week in barcelona" carousel for @exchangestudentlife_bcn.

- `posts/<week>/` slides (JPEG, 1080x1350) + `caption.txt`
- `publish.py` publishes a post folder via the Instagram Graph API (dry run by default)
- Actions → "Publish weekly carousel" → Run workflow (tick *publish* to really post)
- Secret needed: `IG_ACCESS_TOKEN` (system user esl-autopublisher)


## Fully automatic weekly flow (since 4 Dec 2026)
1. A scheduled Claude task runs every Monday morning, researches the week (see RESEARCH_PLAYBOOK.md),
   writes `posts/<monday>/week.json` + `caption.txt` + `sources.md`.
2. `python3 build.py posts/<monday>/week.json` renders the v8 slides (render.py, photos/).
3. Pushing to `main` triggers the workflow: every newly added `posts/*/caption.txt` folder is published to Instagram.
