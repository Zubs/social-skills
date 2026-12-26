---
name: social-posts
description: Write ready to post social media content for whichever platforms the user names (LinkedIn, X/Twitter, Instagram, Facebook, Threads, TikTok, Bluesky, WhatsApp Status), adapted to each one, with optional images made from the styles or theme in the user's repository. Use it whenever the user wants to post, announce, launch or promote something, asks for a caption, tweet, thread, LinkedIn post, carousel, social image or content for the week, or wants the same news on several platforms, even if they name only one. If they want the post to have a video, it calls the short-video skill. Drafts only - it never posts.
---

# Social posts

Turn one piece of news into a post for each platform the user named, in their voice, with matching pictures if wanted. The result is something they can copy and post without editing.

## 1. Settle the brief

Look in the request, the conversation and the repository first. Ask in one message only for what is missing and would change the result.

- **Platforms.** If none is given, ask.
- **What it is about, and the one action** a reader should take.
- **Media.** Text only, images, or a video. If the user did not say, write the text and offer images in one line.
- **Link and date**, if there is one.

Then read what the project already has:

- **Voice and facts:** brand, positioning and writing guides, feature lists, earlier posts. Match earlier approved posts.
- **Look:** design tokens, theme files, CSS variables, Tailwind config, fonts, logos, brand folders, and earlier social images.

Every claim must be true today. Check features against the project, not memory, and leave out anything unfinished, private or not public yet. Do not invent numbers, quotes or customers.

## 2. Write each post for its platform

Read `references/platforms.md`. Give each platform its own version instead of trimming one text: people open them for different reasons, and copies read as spam to anyone who follows both.

- The first line has to earn the second, because most feeds cut the rest.
- One idea and one action per post.
- Specific beats grand: what it does, not how exciting it is.
- Keep names, numbers and phrases the same across platforms, and the same as in the images or video.
- If the project tags links by source (such as `?ref=` or `utm_source`), give each platform its own tag. Check that the tag is really recorded. If there is no tagging, use the plain link.

Count characters with a command where a limit is close.

## 3. Images, if wanted

Read `references/images.md`. Use the project's own colours, fonts and logo when they exist. If there are none, propose one simple direction and say that it is new.

## 4. Video, if wanted

Load the `short-video` skill the way your agent loads skills (installed as a Claude Code plugin, its name is `social-skills:short-video`). If your agent has no way to load one, read `../short-video/SKILL.md` and follow it. Pass on the platforms, product, goal, facts, brand files and date so it does not ask again. It researches the niche and waits for the user to approve a format before making anything, so say that up front.

Draft the text while the format is being agreed, but finish it after the video exists, so that both show the same things. If that skill is not available, say so and offer images instead.

## 5. Hand over

If the project has a place for posts, save them there in its format. Otherwise save one file, such as `social/<date>-<topic>.md`. For each platform include:

- the text in a code block, ready to copy
- the media files in order, with alt text
- the link used

Then list what the user must do first, such as changing a bio link. Show short posts in the reply as well.

Drafts only. Posting, scheduling or sending anything needs the user's clear yes for that post, on that platform. Mark posts as drafts until the user approves them, and do not record something as posted unless they say it was.
