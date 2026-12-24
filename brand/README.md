# Brand kit

<img src="logo.svg" width="420" alt="openclone">

In a good workshop every tool has its painted place on the board, so you can see what's missing. That is
what the catalogue does, and the whole look comes from it. Open [`kit.html`](kit.html) in a browser to see
everything on one page.

## Logo

The mark is a combination spanner. The closed ring is the **o** and the open jaw is the **c**.

| File | Use |
| --- | --- |
| [`logo.svg`](logo.svg) | On board green or white |
| [`logo-light.svg`](logo-light.svg) | On anything dark |
| [`mark.svg`](mark.svg) | Where the name is already next to it |
| [`icon.svg`](icon.svg), [`icon.png`](icon.png) | App icon and browser tab. The PNG has square corners, for profile pictures |
| [`social.png`](social.png) | The picture shown with a link |

- The mark always lies flat. Don't turn it.
- Keep it at least 20 pixels wide, with the width of the ring's hole free on every side.
- Write openclone in small letters, also at the start of a sentence.

## Colour

| Role | Light | Dark |
| --- | --- | --- |
| Board green | `#a9d6b9` | `#17443a` |
| Bottle green, for text and tools | `#10302a` | `#d3ebdb` |
| Gap red | `#d2330f` | `#ff6a45` |
| Page | `#ffffff` | `#0c211c` |
| Quiet text | `#4a625b` | `#9db8ab` |

Red marks a tool that is missing or falls short, and nothing else. It has a contrast of 3.1 to 1 on board
green, which is enough for shapes and too little for text.

## Type

[Familjen Grotesk](https://github.com/Familjen-Sthlm/Familjen-Grotesk), under the SIL Open Font License. Bold
for headings, tool names and buttons, regular for the rest, at 16 pixels or more. Large headings have -3%
spacing and a line height of 1. The font file is in [`site/public/fonts`](../site/public/fonts).

## Tools

[`tools`](tools) holds one shape for each category. `SHAPES` in
[`scripts/webpage.py`](../scripts/webpage.py) says which is which. A new category needs a new shape: a solid
silhouette on a 48 unit square, in one path, with corners rounded by about 1 unit and cuts at least 2 units
wide so they stay open when it is small.

The state changes the shape as well as the colour, so it still reads in black and white:

| State | Shape |
| --- | --- |
| Exists | Solid |
| Falls short | A smaller tool on its red place |
| New | Outline only |
| Needs people | Hanging crooked |
| Missing | The empty place, in red |

## Words

Say what's there, then what's missing. Name the open project and what it lacks: "GIMP can't edit in CMYK"
helps someone decide. Never promise a tool before it is released, and never use another company's logo.
