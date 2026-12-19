# Conf Muslim '26 Hackathon

Team build for the Conf Muslim '26 Hackathon (Sat 19 Dec 2026, Sunway University).

> Track: Islamic Technology & Gamified Learning. A 2D top-down story RPG: a little boy walks through his village in Act 1, helps villagers through learning minigames, and can ask the village elder questions (answered only from the game's own sourced content, via Nebius).

**Live:** https://conf-muslim-26.vercel.app (every push to `main` redeploys)

## Team workflow

- **Content team:** edit only `content/act1.json`. Replace every `PLACEHOLDER`. Each minigame is one of three types: `order` (put steps in order), `match` (pairs, Arabic works), `quiz` (multiple choice, `answer` is the 0-based index of the right choice). Every minigame needs a real `source`. NPC `x`/`y` are tile positions on a 30×20 map (keep them off houses/trees; ask before moving).
- **Art:** drop PNGs into `public/assets/` with these exact names and they replace the coloured blocks: `player.png`, `npc.png` (tinted per NPC colour; a white/light base sprite works best), `grass.png`, `path.png`, `tree.png`, `house.png`, `water.png`, `flower.png`. Square, ideally 16×16 or 32×32, pixel art. Note the licence of each pack (CC0 preferred) for the README.
- **Run locally:** `npm install`, then `npm run dev`. The elder needs `vercel dev` (or the live site) because it calls `/api/ask`.

## Submission checklist (cutoff 15:30 MYT, aim for 14:50)

Submit on the Developer Hub (`build.theconfidentmuslim.app/submit`). Share the receipt code with the team.

| Field | Rule |
|---|---|
| title | 2–80 chars, product name |
| tagline | 10–140 chars, "We help [who] [do what] by [how]." |
| description | 50–5000 chars, four short paragraphs: problem + who, how it works, what's real vs mocked, what's next |
| track | exactly one: Community-Led Crisis Response / Islamic Technology & Gamified Learning / Bring Your Own Idea |
| repoUrl | **public** github.com repo (this one, flip to public before submitting) |
| videoUrl | YouTube, 2–3 min, Public or Unlisted (check in a private window) |
| techStack | 2–300 chars, what we actually used |
| demoUrl | optional, `https://`, test it on a phone |

## How we're scored (organiser IG post, 18 Dec)

Round 1 (15:30–16:30): five judges score every submission 1–10 on each of (weights from the Hub submit page):

1. **Working build** (30)
2. **Technical quality** (20)
3. **Problem & track fit** (20)
4. **Originality** (15)
5. **Submission clarity** (15)

They look at the demo video, public repo, live link, description and the sponsor tools used (so name Kiro / Nebius in techStack if we use them). "A working core beats visual polish."

Round 2 (from 16:35, JC3): **top 10** pitch live, 3 min pitch + demo, 2 min Q&A. Winners at 17:45.

Prizes: RM 500 / 300 / 200. Mobbin Pro 1 year for top 3. Nebius Token Factory credits $1,000 (1st), $500 (2nd).

## Demo video (2–3 min)

1. Problem and user (20 s)
2. Main task end to end (90 s)
3. Tools, what's real vs mocked (20 s)
4. Next steps (10 s)

## Setup

```bash
cp .env.example .env   # fill in keys, never commit .env
```

Model calls go through server code only. Nebius Token Factory is OpenAI-compatible:
base URL `https://api.tokenfactory.eu-south1.nebius.com/v1/` (what the Token Factory console shows), key in `NEBIUS_API_KEY`.
Check the key works: `node --env-file=.env scripts/nebius-check.mjs`.
Save two or three real responses to replay if the network or rate limit fails on stage.

## Schedule (IG venue post)

| Time | Where | |
|---|---|---|
| until 15:30 | LT 7 & LT 8 | Build sprint, mentors here |
| 12:30–14:00 | Fresco | Lunch, teams in turns |
| ~13:10 | Prayer room | Zuhr |
| **15:30** | | **Submissions lock** |
| 15:30–16:15 | Sponsor booths | |
| 16:15 | JC3 | HackDev talk |
| 16:25 | Prayer room | Asr |
| 16:35 | JC3 | Top 10 pitches |
| 17:45 | JC3 | Winners |
