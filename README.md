# Social skills for Claude Code

Two skills that take you from "we should post about this" to a post you can copy, with pictures or a video if you want them.

| Skill | What it does |
|---|---|
| [`social-posts`](skills/social-posts/SKILL.md) | Writes a separate post for each platform you name, with images in your project's own style if you want them. Calls `short-video` when the post needs a video |
| [`short-video`](skills/short-video/SKILL.md) | Studies what works in your niche, recommends one format, then makes an original video with your real product |

Neither skill posts anything. You get drafts and files, and you decide what goes out.

## Install

In Claude Code:

```text
/plugin marketplace add Zubs/social-skills
/plugin install social-skills@zubs
```

Or copy the skills yourself, for every project on your computer:

```bash
git clone https://github.com/Zubs/social-skills.git
mkdir -p ~/.claude/skills
cp -R social-skills/skills/* ~/.claude/skills/
```

Keep both folders side by side, because `social-posts` uses the video skill's renderer for images.

## Use

Ask in your own words, or call a skill by name. Installed as a plugin, the names start with `social-skills:`.

```text
/social-skills:social-posts Announce our new export feature on LinkedIn, X and Instagram

/social-skills:social-posts Launch post for LinkedIn and Instagram, with three images in our brand style

/social-skills:short-video A 25 second video of our booking app for Reels and TikTok
```

If you copied the folders instead, use `/social-posts` and `/short-video`.

## How the video skill works

1. **Brief.** It reads your project for what the product is, who it is for and how it looks, and asks only for what is missing.
2. **Research.** For each niche it looks at 10 of the biggest accounts it can find and the top 10 videos of each, then studies the strongest closely.
3. **Recommendation.** It picks the format that suits you best, shows the evidence, and **waits for your answer**.
4. **Making it.** It captures your real product with made up data, adds captions, a pointer, camera moves and an original tune, and renders an MP4.
5. **Checking.** It checks size, length, loudness and frames, then hands over the file with alt text.

It ranks videos by likes per 100 views as well as by views, because views can be bought.

## Requirements

Writing posts needs only Claude Code. The rest depends on what you ask for:

| For | You need |
|---|---|
| Research | A browser tool Claude can use, such as Claude in Chrome |
| Images and video | macOS with Xcode's command line tools (`xcode-select --install`) |
| Video | [ffmpeg](https://ffmpeg.org) (`brew install ffmpeg`) |
| The tune | Python 3 with `numpy` and `soundfile` (`pip install -r requirements.txt`) |

There is no Windows or Linux renderer yet. On those, the skills can still research, plan and write.

## Good to know

- **"Top 10" means the most viewed of the recent videos a page shows.** Instagram shows about 45 reels when you are signed out. LinkedIn hides views, and X shows few posts.
- **Research opens public profiles in a browser.** Platforms have their own terms on automated visits. Read them, and decide what is right for you.
- **It borrows ideas, not content.** The skill is told never to copy another video's footage, music or words.
- **Claude can't hear.** It checks loudness and timing. Listen before you post.
- **The first recording may ask for permission.** macOS asks before an app can record the screen.
- **Platform limits change.** The notes in `references/platforms.md` are a guide.

## Documentation

- [Video tools](docs/video-tools.md): each script, the cues file and the scene helpers, for making a video by hand or changing one
- [Research method](skills/short-video/references/research.md)
- [Making a video](skills/short-video/references/making.md)
- [Writing for each platform](skills/social-posts/references/platforms.md)

## Contributing

Issues and pull requests are welcome. The most useful ones are a renderer for Windows and Linux, fixes when a site changes and a research script stops working, and corrections to platform limits.

Before a pull request, run:

```bash
claude plugin validate . --strict
```

If you changed a script, build the starter video too, as shown in [Video tools](docs/video-tools.md).

## Licence

[MIT](LICENSE)
