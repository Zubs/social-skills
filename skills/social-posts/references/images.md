# Making images

Build each image as a web page and photograph it. Text stays exact and the brand's real fonts and colours are used. Image generation models misspell words and invent interfaces, so use them only for backgrounds or illustration, and only when the user wants that.

## Sizes

| Use | Size |
|---|---|
| Instagram, LinkedIn and Facebook feed | 1080x1350 |
| Square, safe everywhere | 1080x1080 |
| X, link previews | 1600x900 |
| Stories, WhatsApp Status | 1080x1920 |

One 1080x1350 set usually serves LinkedIn, X and Instagram. Make more sizes only when they are needed.

## Design

- One idea per image, readable at phone size: nothing smaller than about 28 pixels on a 1080 wide image.
- Reuse the layout of earlier approved images if there are any.
- Show the real product. Use captures of the real app or site with made up data, not redrawn screens. Ask first if only a mockup is possible.
- For a set, the first image must make sense alone, and all share one layout.

## Rendering

The `short-video` skill's renderer makes stills too, on Windows, macOS and Linux. It sits beside this skill's own folder, so `<skills>` below is the folder that holds both. It needs Chrome, Edge or Chromium, and `<python>` is a Python with `websocket-client` installed (ask before installing). The page needs `<script>function render() {}</script>`:

```text
<python> <skills>/short-video/scripts/render.py <page.html> 1 0 1 <folder> 1080 1350
```

It saves `00.00.png`; rename it. If it cannot run, use a browser tool's screenshot or Playwright if it is already installed.

Then open every image and check for clipped text, wrong fonts, spelling, and private data. Write alt text that says what it shows, including the words in it.
