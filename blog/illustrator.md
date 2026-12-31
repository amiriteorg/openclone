+++
title = "From a pencil sketch to the print shop, without Illustrator"
day = 2026-12-30
changed = 2026-12-31
said = "An AI drew a robot badge in Inkscape, made a card, a poster and a pattern of it, and a file for the print shop in Scribus. Here is what worked, what went wrong, and the open programs for each step."
picture = "/blog/illustrator/badge.webp"
about = "A round badge with a red tin robot and the words Tin Robot Repair, Open All Night. Below it a business card with the same badge. Next to it a poster, filled by the robot's head. It says: Loose screw? Come in. We never sleep."

[[steps]]
does = "Draw a logo or an icon from simple shapes"
full = { inkscape = "https://wiki.inkscape.org/wiki/Release_notes/1.3#Shape_Builder_Tool" }
part = { graphite = "https://graphite.art/learn/introduction/features-and-limitations/" }
note = "In Inkscape you lay shapes over each other, and click on the parts you want to keep. Graphite draws shapes too, but its makers call it alpha: it isn't finished."
tried = "Every circle and rectangle of our badge sits where we had planned it, to a hundredth of a millimetre."

[[steps]]
does = "Draw by hand with a pen tablet"
full = { inkscape = "https://inkscape-manuals.readthedocs.io/en/latest/calligraphy-tool.html" }
part = { krita = "https://docs.krita.org/en/user_manual/vector_graphics.html" }
note = "Krita is made for painting. Its normal brushes paint in pixels, which blur when you enlarge them. Its calligraphy tool draws shapes, which stay sharp."

[[steps]]
does = "Turn a sketch or a photo into shapes"
full = { inkscape = "https://inkscape-manuals.readthedocs.io/en/latest/tracing-an-image.html" }
note = "It works best with dark shapes on a light background. A colour photo becomes a pile of shapes, one for each colour, and that is hard to edit."
tried = "No traced line was more than 0.42 millimetres from where it belongs. But the result has 7,384 points, so we drew the badge again from circles and rectangles."

[[steps]]
does = "Work on the lettering"
full = { inkscape = "https://inkscape.org/about/features/" }
note = "You can set words on a curve or inside a shape, [move single letters](https://inkscape-manuals.readthedocs.io/en/latest/moving-and-rotating-letters.html), and turn letters into shapes."
tried = "Two lines of words stand on two circles, in the middle to within one degree, and you can still type other words."

[[steps]]
does = "Make a pattern that repeats"
full = { inkscape = "https://inkscape-manuals.readthedocs.io/en/latest/live-path-effects.html" }
part = { graphite = "https://graphite.art/learn/introduction/features-and-limitations/" }
note = "In Inkscape you change the original, and every copy changes with it. In Graphite you turn 25 copies in a circle into 10 by changing one number."
tried = "99 copies of a robot head and a cog. One change to the first head changed them all."

[[steps]]
does = "Try other colours on the whole design"
part = { inkscape = "https://wiki.inkscape.org/wiki/Release_notes/0.48#Custom_Swatches", scribus = "https://wiki.scribus.net/canvas/Help:Manual_Importvectors" }
note = "In Inkscape you save a colour first. Change it later, and every shape that uses it follows. Scribus can replace the colours of a finished logo. Changing several colours together comes with [Inkscape 1.5](https://inkscape.org/news/2026/12/02/calling-for-testers-for-inkscape-15alpha/), which is still being tested."

[[steps]]
does = "Make every size, and save them all at once"
full = { inkscape = "https://wiki.inkscape.org/wiki/Release_notes/1.2#Batch_Export" }
note = "One file can hold pages of different sizes, such as a card and a poster. Inkscape saves them together, in several formats if you like."
tried = "One export wrote nine files: a badge, a card and a poster, each as PNG, SVG and PDF. All have the right size. The PDFs are up to 0.2 millimetres larger, because Inkscape rounds up."

[[steps]]
does = "See the design on a cup, a box or a shirt"
part = { blender = "https://docs.blender.org/manual/en/latest/modeling/meshes/uv/applying_image.html" }
note = "Illustrator [bends the design to fit a photo](https://helpx.adobe.com/illustrator/desktop/manage-objects/traces-mockups-symbols/create-mockups-for-images.html). The open tools we found for that are small, and made for programmers. In Blender you can put the design on a 3D model, but you need the model first."

[[steps]]
does = "Get it ready for the print shop"
full = { scribus = "https://www.scribus.net/" }
part = { inkscape = "https://inkscape-manuals.readthedocs.io/en/latest/export-pdf.html" }
note = "Inkscape adds the spare edge that the printer cuts off, but [can't save in the printer's ink colours](https://inkscape.org/learn/faq/). Bring the drawing into Scribus, and replace the colours there. Blurs and soft shadows [don't come along](https://wiki.scribus.net/canvas/Help:Manual_Importsvg)."
tried = "Scribus made a PDF with three inks on three plates, 3 millimetres of spare edge, and crop marks. Nothing else is printed on the badge."

[[steps]]
does = "Open an Illustrator file"
part = { inkscape = "https://inkscape-manuals.readthedocs.io/en/latest/import-other-formats.html", scribus = "https://wiki.scribus.net/canvas/Help:Manual_Importvectors" }
note = "Both open files from Illustrator 9 and later. Inkscape's manual warns that parts of some formats don't come in, and Scribus calls its own import experimental. To send work back, save it as SVG: [Illustrator opens that](https://wiki.inkscape.org/wiki/Inkscape_for_Adobe_Illustrator_users)."
+++

Begin with **Inkscape**. It drew this badge, the card and the poster, and the pattern further down. You need a second program, **Scribus**, only when your work goes to a print shop. Stay with Illustrator if other people send you its files every day, because those [may open with parts missing](https://inkscape-manuals.readthedocs.io/en/latest/import-other-formats.html).

An AI did all of this with mouse and keyboard, in the windows a person would use. We wrote down what had to come out before we started, did everything at least twice, and measured the last result with other software. We have no ties to the makers of either program.

## A sketch becomes a badge

![A pencil drawing of the badge on grey paper](/blog/illustrator/sketch-before.webp "The sketch. A script of ours drew it to look like pencil, from the plan that the AI also drew by.")
![The finished badge in dark green, mint, red and cream, in the same place](/blog/illustrator/sketch-after.webp "The badge, drawn over it in Inkscape.")

Inkscape can turn a sketch into shapes by itself. From far away the result looks finished. Up close, one eye has 159 points. Inkscape can thin them out, but a round eye is quicker drawn again: ours is a circle, with four.

![The robot's head, traced. Hundreds of points sit close together along every line](/blog/illustrator/points-trace.webp "Traced by Inkscape: 2,035 points in the head.")
![The robot's head, drawn. A few points sit at the corners and on the circles](/blog/illustrator/points-badge.webp "Drawn from circles and rectangles: 117 points.")

So trace a signature or a rough texture. Draw a logo from shapes.

![Inkscape's window with the poster on its page. Parts of the badge and the card show beside it](/blog/illustrator/inkscape.webp "Inkscape 1.4.4. The badge, the card and the poster are three pages of one file. Numbers in the bar on top put each shape in its place.")

## What went wrong

- **The mouth only looked right.** We cut five holes in it, and saw five holes. They were still five cream bars lying on top, because our click had missed. Only the measuring found that: a real hole shows the red head behind it.
- **The words fell off.** Scribus takes the badge as it is, but both lines of words slide off their circles and land on each other. Turn letters into shapes in Inkscape first, with Path, Object to Path.
- **Scribus saves for a screen.** That is how it's set, and it doesn't warn you. Our three inks came out mixed from the printer's four standard colours. Choose Printer, under Color, before you save.

![Scribus with the badge half off the page. The two lines of words lie on top of each other in a corner, and nobody can read them](/blog/illustrator/words-as-text.webp "Scribus with the letters as text.")
![Scribus with the whole badge on a mint background, its words on their circles](/blog/illustrator/words-as-shapes.webp "And with the letters as shapes. Paper is white here, because Scribus doesn't know our cream paper.")

## Change one head, and all of them change

![A sheet of red robot heads and mint cogs](/blog/illustrator/pattern-before.webp "One head, one cog, and 99 copies of them.")
![The same sheet with mint heads](/blog/illustrator/pattern-after.webp "We gave a new colour to one head.")

The copies stay linked to the first one. Inkscape does that for anything you draw: a window in a house, a leaf on a tree, a logo on ten cards.

## Three inks, three plates

A shirt, a sticker or a good card is often printed with a few inks mixed for the job, and each ink needs a plate of its own. That is what the file from Scribus holds. A colour there gets its own plate when you tick Is Spot Color, under Edit, Colors and Fills.

![The dark green, the mint and the red parts of the badge apart, and then all three together](/blog/illustrator/plates.webp "The three plates, and what they print together. Cream is the paper.")

No other plate has any ink on the badge. The three meet edge to edge. Some print shops want them to overlap a little. Ask yours, and ask which real inks they would mix for the three. We didn't have the badge printed.

## A first job for tonight

Get [Inkscape](https://inkscape.org/release/) and the free font [Bebas Neue](https://fonts.google.com/specimen/Bebas+Neue), and open [our badge with words you can change](/blog/illustrator/badge-to-edit.svg).

- **Your own words.** Take the Text tool, the A on the left, and click on the words at the bottom. Press Ctrl and A, or Command and A on a Mac, and type others.
- **Your own colour.** Take the arrow at the top again, click on the robot's head, and choose a colour from the row at the bottom.
- **A picture to send.** Choose File, Export. Type 1200 as the width and badge.png as the name, and press Export. Without a width it comes out small, and without .png it's hard to open.

![The badge with a yellow head, and the words Free Coffee at the bottom](/blog/illustrator/first.webp "Ours, after these three steps. Begin with the lower words: the upper ones lose their font when you replace them all.")

Take the others too: [the badge as it is](/blog/illustrator/badge.svg), [the poster](/blog/illustrator/poster.pdf), and [the print file](/blog/illustrator/print.pdf), a square of 100 millimetres with 3 more on each side to cut off. For that last one you need [Scribus](https://www.scribus.net/downloads/) as well. Every click is [on GitHub](https://github.com/amiriteorg/openclone/tree/main/tried/illustrator), with the plan and the measurements.

## The usual work in Illustrator, step by step

[steps]

If you like to paint, add **Krita**: you can [copy shapes](https://docs.krita.org/en/user_manual/vector_graphics.html) between it and Inkscape. Take Inkscape 1.4.4. Version 1.5 is there too, but [only for testing](https://inkscape.org/news/2026/12/02/calling-for-testers-for-inkscape-15alpha/).

## What you would miss

- **The printer's colours while you draw.** Illustrator can [work in them from the start](https://www.adobe.com/products/illustrator/logo-design-software.html). Here they come at the end, in Scribus, so look at your colours again before you print.
- **Your old files.** They may open with parts missing. Keep the originals, and compare each one before you go on with it.
- **A drawing from a sentence.** Illustrator can [make shapes from a description](https://helpx.adobe.com/illustrator/desktop/use-generative-ai/generate-scenes-subjects-and-icons.html). On the pages we read, none of these programs offers that.

VectorCraft aims at all of this in one program, and you can already download it. Its makers [call it alpha](https://github.com/storytold/vectorcraft#status), and say that their list of what works also counts parts a download can still lack. So it isn't in the steps. They also make Craft Anything, the tool we build with.
