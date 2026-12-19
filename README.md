# Conf Muslim '26 Hackathon

Team build for the Conf Muslim '26 Hackathon (Sat 19 Dec 2026, Sunway University).

> Project name, track and pitch: TODO, decided on the day.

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

Round 1 judges read the description and tech stack and watch the video; they don't read all the code. Top 5 pitch live (4 min + 2 min Q&A), so have slides ready during Round 1.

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
base URL `https://api.tokenfactory.nebius.com/v1/`, key in `NEBIUS_API_KEY`.
Save two or three real responses to replay if the network or rate limit fails on stage.

## Schedule

| Time | |
|---|---|
| 10:30–15:30 | Build sprint |
| **15:30** | **Submission cutoff** |
| 15:30–16:30 | Round 1 judging, 5 finalists announced |
| 16:40– | Finalist pitches |
