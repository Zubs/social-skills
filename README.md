# Social skills for AI agents

Two skills that take you from "we should post about this" to a post you can copy, with pictures or a video if you want them.

| Skill | What it does |
|---|---|
| [`social-posts`](skills/social-posts/SKILL.md) | Writes a separate post for each platform you name, with images in your project's own style if you want them. Calls `short-video` when the post needs a video |
| [`short-video`](skills/short-video/SKILL.md) | Studies what works in your niche, recommends one format, then makes an original video with your real product |

They work in OpenCode, Claude Code, Codex, Gemini CLI, Cursor and other agents that read `SKILL.md` files, on Windows, macOS and Linux.

Neither skill posts anything. You get drafts and files, and you decide what goes out.

## Install

**Any agent**, with [Node.js](https://nodejs.org):

```bash
npx skills add Zubs/social-skills --global
```

It asks which agents to install for. To choose yourself, add `--agent opencode`, `--agent codex` and so on. Leave out `--global` to install for one project only.

**Claude Code**, as a plugin:

```text
/plugin marketplace add Zubs/social-skills
/plugin install social-skills@zubs
```

**By hand**, without Node.js. `~/.agents/skills` is read by OpenCode, Codex, Gemini CLI, Cursor and others. For Claude Code, use `~/.claude/skills`.

macOS and Linux:

```bash
git clone https://github.com/Zubs/social-skills.git
mkdir -p ~/.agents/skills
cp -R social-skills/skills/* ~/.agents/skills/
```

Windows, in PowerShell:

```powershell
git clone https://github.com/Zubs/social-skills.git
New-Item -ItemType Directory -Force "$HOME/.agents/skills"
Copy-Item -Recurse -Force social-skills/skills/* "$HOME/.agents/skills/"
```

Restart your agent afterwards if it does not see the skills.

Keep both folders side by side, because `social-posts` uses the video skill's renderer for images.

## Use

Ask in your own words, in any agent:

```text
Announce our new export feature on LinkedIn, X and Instagram

Launch post for LinkedIn and Instagram, with three images in our brand style

Make a 25 second video of our booking app for Reels and TikTok
```

If your agent does not pick the skill up, name it: "use the social-posts skill". In Claude Code you can also type `/social-posts` and `/short-video`, or `/social-skills:social-posts` and `/social-skills:short-video` if you installed the plugin.

## How the video skill works

1. **Brief.** It reads your project for what the product is, who it is for and how it looks, and asks only for what is missing.
2. **Research.** For each niche it looks at 10 of the biggest accounts it can find and the top 10 videos of each, then studies the strongest closely.
3. **Recommendation.** It picks the format that suits you best, shows the evidence, and **waits for your answer**.
4. **Making it.** It captures your real product with made up data, adds captions, a pointer, camera moves and an original tune, and renders an MP4.
5. **Checking.** It checks size, length, loudness and frames, then hands over the file with alt text.

It ranks videos by likes per 100 views as well as by views, because views can be bought.

## Requirements

Writing posts needs only your agent. The rest depends on what you ask for:

| For | You need |
|---|---|
| Research | A browser tool your agent can use, such as the free [Playwright MCP server](https://github.com/microsoft/playwright-mcp) or Claude in Chrome |
| Images | Python 3.9 or newer with `websocket-client`, and Chrome, Edge or Chromium |
| Video and the tune | The same, plus `numpy`, `soundfile` and [ffmpeg](https://ffmpeg.org) |
| Recording an app's window | macOS: Xcode's command line tools (`xcode-select --install`). Linux: X11 and `xdotool`. Windows: nothing more |

`pip install -r requirements.txt` gets the Python packages. For ffmpeg, use `brew install ffmpeg`, `winget install ffmpeg` or `sudo apt install ffmpeg`.

## Good to know

- **"Top 10" means the most viewed of the recent videos a page shows.** Instagram shows about 45 reels when you are signed out. LinkedIn hides views, and X shows few posts.
- **Research opens public profiles in a browser.** Platforms have their own terms on automated visits. Read them, and decide what is right for you.
- **It borrows ideas, not content.** The skill is told never to copy another video's footage, music or words.
- **The model matters.** The skills are long instructions with several steps, and checking frames needs a model that can see images. Small free models may skip steps, so look at the result yourself.
- **Agents can't hear.** They check loudness and timing. Listen before you post.
- **The first recording may ask for permission.** macOS asks before an app can record the screen.
- **Wayland has no window recording.** On Linux it needs X11. Rendering works on both.
- **Platform limits change.** The notes in `references/platforms.md` are a guide.

## Documentation

- [Video tools](docs/video-tools.md): each script, the cues file and the scene helpers, for making a video by hand or changing one
- [Research method](skills/short-video/references/research.md)
- [Making a video](skills/short-video/references/making.md)
- [Writing for each platform](skills/social-posts/references/platforms.md)

## Contributing

Issues and pull requests are welcome. The most useful ones are fixes when a site changes and a research script stops working, and corrections to platform limits.

If you changed a script, run the smoke test, which builds a short video and a still. GitHub runs it on Windows, macOS and Linux too.

```bash
python tests/smoke.py
```

If you have Claude Code and changed the plugin files, also run `claude plugin validate . --strict`.

## Licence

[MIT](LICENSE)
