# Brand kit

<picture>
<source srcset="logo.svg" media="(prefers-color-scheme: dark)">
<img src="logo-dark.svg" width="420" alt="openclone">
</picture>

openclone makes open copies of paid tools, so the look comes from a photocopier: a dark room, and one light
that shows how far the copying has come. Open [`kit.html`](kit.html) in a browser to see everything on one page.

Three rules cover most cases:

1. Everything is near-black, white and grey. The accent marks only what is active.
2. The data is the picture. One dot is one paid tool, and a drawing is finished as far as open software covers it.
3. Each thing has one form. If something needs a legend, make it simpler.

## Logo

A solid **o**, and the ring copied from it. The solid o always comes first.

| File | Use |
| --- | --- |
| [`logo.svg`](logo.svg) | On anything dark |
| [`logo-dark.svg`](logo-dark.svg) | On white and light colours |
| [`mark.svg`](mark.svg) | On dark, where the name is already next to it |
| [`icon.svg`](icon.svg), [`icon.png`](icon.png) | App icon and browser tab. The PNG has square corners, for profile pictures |
| [`social.png`](social.png) | The picture shown with a link |

- Keep the mark at least 20 pixels wide, with half its height free on every side.
- Write openclone in small letters, also at the start of a sentence.

## Colour

| Role | Colour | Contrast on Page |
| --- | --- | --- |
| Lamp, the accent | `#86f7c5` | 15.1 to 1 |
| Ink, for text and what is covered | `#f0f0ee` | 17.2 to 1 |
| Quiet, for text that comes second | `#919197` | 6.3 to 1 |
| Line | `#212124` | Decoration only |
| Raised, for fields and rows you point at | `#121214` | |
| Page | `#0b0b0c` | |

Lamp marks the thing you picked, the thing you point at, and the edge of a drawing. A plain button is Ink, and
turns to Lamp when you point at it. The site has no light version.

## Type

[Host Grotesk](https://github.com/Element-Type/HostGrotesk) for everything you read: semibold with -3 to -4.5%
spacing for headings, regular for text, at 15 pixels or more. [Geist Mono](https://github.com/vercel/geist-font)
for figures and the names under a chart. Both are under the SIL Open Font License, and the files are in
[`site/public/fonts`](../site/public/fonts).

## States

| State | Form | Means |
| --- | --- | --- |
| Covered | Solid dot | Open, looked after, over a year old |
| Almost covered | Half dot | Open, but new, short of a main part, or hardly looked after |
| Missing | Ring | Nothing open does the whole job |

The form carries the meaning, so it works without colour. The seven exact reasons are in
[`docs/method.md`](../docs/method.md).

## Drawings

[`drawings`](drawings) has one for each category, named after its id in `data/tools.toml`. A tool we start with
can have its own, named after the tool. A new category needs a new drawing:

- A sheet of 200 by 140, with the subject between 20 and 180 from the left and 5 pixels free at the top and bottom.
- Two paths of open lines and no fills. The first is the outline, 1.3 wide. The second is the detail, 0.7 wide.
- Draw how the thing works, not an icon for it: the tracks of a video, the joints of a bracket.

`scripts/webpage.py` cuts each one at the share that is covered, and dots the rest.

## Words

Say what's there, then what's missing. Name the open project and what it lacks: "GIMP can't edit in CMYK"
helps someone decide. Never promise a tool before it is released, and never use another company's logo.
