---
name: short-video
description: Research and make a short social video for one or more platforms (Instagram Reels, TikTok, YouTube Shorts, LinkedIn, X, WhatsApp Status). Before making anything it studies the user's niche - the 10 biggest accounts in each niche and each account's top 10 videos - and picks the one whose format fits the product best, then makes an original video in that spirit with real product footage, captions and a tune. Use it whenever the user wants a reel, short, promo, launch, teaser, demo or product video, asks what videos work in their niche, shares a reel as inspiration, or names a platform to make a video for, even if they do not mention research. The social-posts skill calls it when a post needs a video. Not for editing existing long footage or for plain screen recordings.
---

# Short video

The value of this skill is in the order: learn what already works in the niche, agree one format with the user, then make it. A video made before the research is a guess, and remaking one costs far more than asking.

Scripts are in `scripts/`, a working starter in `assets/starter/`. They run on Windows, macOS and Linux, and need Python 3.9 or newer with `numpy`, `soundfile` and `websocket-client`, plus ffmpeg and Chrome, Edge or Chromium. Check what is present first, and ask before installing anything. Paths here are relative to this skill's folder.

## 1. Settle the brief

Find these in the request, the conversation and the repository before asking. Ask only for what is still missing and would change the work, in one message.

- **Platforms.** One or a list. If none is given, ask.
- **Product and goal.** What it is, who it is for, and the one action a viewer should take. Look for positioning, brand and feature documents.
- **Niches.** Propose one to three from the product (for example "developer tools" and "SQL creators"). Say which you picked and go on, unless they are really unclear.
- **Limits.** Date needed, features that may be shown, anything off limits. Show only what works today.

## 2. Research

Read `references/research.md` and follow it: 10 accounts per niche, the top 10 videos of each, then a close look at the strongest. Do this even when the user shared a video they like; treat theirs as one more candidate.

Never read stale research. Earlier research is stale when it is more than 7 days old. Judge its age from the date in the file name, before opening it, and treat a file with no date in its name as stale. Do not open, search, quote or build on a stale file, even to compare or to save time: research again from scratch. If research for the same niches is 7 days old or less, use it, say so, and refresh only what is needed.

Save the findings as a file in the project where its planning or marketing notes live, with the date the research was done in its name, such as `video-research-2026-01-31.md`. Start a new file for new research and leave older ones alone. If you refresh only part of a file, keep its original date, so the rest does not pass as new.

## 3. Recommend one, then stop

Report briefly:

- **The pick**, with its link, numbers and why its format suits this product.
- Two or three others, each with the one idea worth borrowing.
- **The video you would make**: a table of times and what is on screen.
- What the research could not see.
- Only the questions that change the video. Usually: is the format right, and what sound (tune, free text to speech voice, both, or none).

Wait for the answer. This is the one gate that always applies.

Borrow structure, pace and framing only. Never download, copy or reuse another video's footage, music, script or wording.

## 4. Make it

Read `references/making.md`. The choices that matter most:

- **Show the real product.** For software, capture the running app with made up data. Do not redraw its screens: viewers who then try it notice, and trust is the point. If real capture is impossible, ask before using mockups. For other products, use the user's own photos and clips.
- **One idea per scene**, three or four scenes, 15 to 30 seconds unless the research says otherwise.
- **Something happens in the first second**, and the first frame works as a cover.
- **It makes sense with the sound off.** Captions carry the story.
- **One master when platforms can share it.** A 1080x1920 file suits Reels, TikTok, Shorts and WhatsApp Status, and works on LinkedIn and X. Make another size only when a platform needs it. See `references/platforms.md`.

Look at still frames before rendering the whole video.

## 5. Check and hand over

Run `scripts/check.py` and look at the sheet it makes. If you cannot view images, say so and ask the user to check it against this list. Look at the frames around each scene change too. Confirm:

- size, length and file size fit every requested platform
- no blank frames, clipped captions, or text under the platform's own buttons
- every claim and feature shown is true today
- no real people's data, secrets, private addresses or notifications in any capture

You cannot hear audio. Say that you checked level and timing only, and ask the user to listen.

Give the user the file, what is real and what was added on top, alt text, and anything left for them to do. Keep the source in the project so it can be changed later. Never post or upload it yourself without a clear yes for that post.

Clean up what you started: recordings, test databases, demo data, servers. Restore any app data you moved.

## When social-posts called this skill

Use its brief and platforms, skip questions it already answered, and return the video path, length, first frame description, alt text and the features shown, so the post text matches the video.
