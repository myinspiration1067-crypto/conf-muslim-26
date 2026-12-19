# Conf Muslim '26 Hackathon

Team build for the Conf Muslim '26 Hackathon (Sat 19 Dec 2026, Sunway University).

> Track: Islamic Technology & Gamified Learning. A 2D top-down story RPG: a little boy walks through his village in Act 1, helps villagers through learning minigames, and can ask the village elder questions (answered only from the game's own sourced content, via Nebius).

**Live:** https://conf-muslim-26.vercel.app (every push to `main` redeploys)

## How it's built

- **Engine** (`src/main.js`, Phaser 3): one-screen tile maps (16x9) stitched into a bigger world through `edges` (walk off a side into the neighbour map), tile maps from text layouts, buildings with doors into other maps, NPCs, 3-direction walk cycles, depth sorting, camera that fits any room size, phone d-pad.
- **Scripts** (`src/script.js`): every conversation, quest and cutscene is a list of steps in `content/act1.json`: dialogue, minigames, walking, emotes, camera pans, fades, title cards, screen shake, flags and conditions, map changes, trigger zones, and **cinematics** (full-screen animated pixel close-ups with dialogue).
- **Minigames** (`src/ui.js`): put-in-order, match-pairs, multiple-choice quiz; new types slot in.
- **Ask Tok Wan** (`api/ask.js`): Vercel function calling Nebius Token Factory (DeepSeek V4.1 Flash). Answers only from the game's own sourced content, cites the source, and redirects ruling questions to parents or an ustaz.
- **Art** (`scripts/art/gen.py`, `scripts/art/cine.py`): every sprite, tile, building, walk cycle and cinematic is drawn in Python code. No third-party art.

## Team workflow

The content team describes the story, characters and minigame ideas; Claude (coding agent) turns them into maps, scripts and mechanics. Sources for every fact come from the content team.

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
