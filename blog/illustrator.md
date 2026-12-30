+++
title = "What people do in Illustrator, and the open programs for each step"
day = 2026-12-30
said = "Adobe's drawing program is for logos, icons, lettering, cartoons and patterns. Here is that work in ten steps, with the open programs for each one."

[[steps]]
does = "Draw a logo or an icon from simple shapes"
full = { inkscape = "https://wiki.inkscape.org/wiki/Release_notes/1.3#Shape_Builder_Tool" }
part = { graphite = "https://graphite.art/learn/introduction/features-and-limitations/" }
note = "In Inkscape you lay shapes over each other, and click on the parts you want to keep. Graphite draws shapes too, but its makers call it alpha: it isn't finished."

[[steps]]
does = "Draw by hand with a pen tablet"
full = { inkscape = "https://inkscape-manuals.readthedocs.io/en/latest/calligraphy-tool.html" }
part = { krita = "https://docs.krita.org/en/user_manual/vector_graphics.html" }
note = "Krita is made for painting. Its normal brushes paint in pixels, which blur when you enlarge them. Its calligraphy tool draws shapes, which stay sharp."

[[steps]]
does = "Turn a sketch or a photo into shapes"
full = { inkscape = "https://inkscape-manuals.readthedocs.io/en/latest/tracing-an-image.html" }
note = "It works best with dark shapes on a light background. A colour photo becomes a pile of shapes, one for each colour, and that is hard to edit."

[[steps]]
does = "Work on the lettering"
full = { inkscape = "https://inkscape.org/about/features/" }
note = "You can set words on a curve or inside a shape, [move single letters](https://inkscape-manuals.readthedocs.io/en/latest/moving-and-rotating-letters.html), and turn letters into shapes."

[[steps]]
does = "Make a pattern that repeats"
full = { inkscape = "https://inkscape-manuals.readthedocs.io/en/latest/live-path-effects.html" }
part = { graphite = "https://graphite.art/learn/introduction/features-and-limitations/" }
note = "In Inkscape you change the original, and every copy changes with it. In Graphite you turn 25 copies in a circle into 10 by changing one number."

[[steps]]
does = "Try other colours on the whole design"
part = { inkscape = "https://wiki.inkscape.org/wiki/Release_notes/0.48#Custom_Swatches", scribus = "https://wiki.scribus.net/canvas/Help:Manual_Importvectors" }
note = "In Inkscape you save a colour first. Change it later, and every shape that uses it follows. Scribus can replace the colours of a finished logo. Changing several colours together comes with [Inkscape 1.5](https://inkscape.org/news/2026/12/02/calling-for-testers-for-inkscape-15alpha/), which is still being tested."

[[steps]]
does = "Make every size, and save them all at once"
full = { inkscape = "https://wiki.inkscape.org/wiki/Release_notes/1.2#Batch_Export" }
note = "One file can hold pages of different sizes, such as a card and a poster. Inkscape saves them together, in several formats if you like."

[[steps]]
does = "See the design on a cup, a box or a shirt"
part = { blender = "https://docs.blender.org/manual/en/latest/modeling/meshes/uv/applying_image.html" }
note = "Illustrator [bends the design to fit a photo](https://helpx.adobe.com/illustrator/desktop/manage-objects/traces-mockups-symbols/create-mockups-for-images.html). The open tools we found for that are small, and made for programmers. In Blender you can put the design on a 3D model, but you need the model first."

[[steps]]
does = "Get it ready for the print shop"
full = { scribus = "https://www.scribus.net/" }
part = { inkscape = "https://inkscape-manuals.readthedocs.io/en/latest/export-pdf.html" }
note = "Inkscape adds the spare edge that the printer cuts off, but [can't save in the printer's ink colours](https://inkscape.org/learn/faq/). Bring the drawing into Scribus, and replace the colours there. Blurs and soft shadows [don't come along](https://wiki.scribus.net/canvas/Help:Manual_Importsvg)."

[[steps]]
does = "Open an Illustrator file"
part = { inkscape = "https://inkscape-manuals.readthedocs.io/en/latest/import-other-formats.html", scribus = "https://wiki.scribus.net/canvas/Help:Manual_Importvectors" }
note = "Both open files from Illustrator 9 and later. Inkscape's manual warns that parts of some formats don't come in, and Scribus calls its own import experimental. To send work back, save it as SVG: [Illustrator opens that](https://wiki.inkscape.org/wiki/Inkscape_for_Adobe_Illustrator_users)."
+++

## Where to begin

**Inkscape** does six of the ten steps, and part of three more, so try that first. Take version 1.4.4. Version 1.5 is there too, but [only for testing](https://inkscape.org/news/2026/12/02/calling-for-testers-for-inkscape-15alpha/).

If your work goes to a print shop, add **Scribus** to prepare the file. If you like to paint, add **Krita**: you can [copy shapes](https://docs.krita.org/en/user_manual/vector_graphics.html) from one to the other.

## What you would miss

- **The printer's colours while you draw.** Illustrator can [work in them from the start](https://www.adobe.com/products/illustrator/logo-design-software.html). Here they come at the end, in Scribus, so look at your colours again before you print.
- **Your old files.** They may open with parts missing. Keep the originals, and compare each one before you go on with it.
- **A drawing from a sentence.** Illustrator can [make shapes from a description](https://helpx.adobe.com/illustrator/desktop/use-generative-ai/generate-scenes-subjects-and-icons.html). On the pages we read, none of these programs offers that.

VectorCraft aims at all of this in one program, and you can already download it. Its makers [call it alpha](https://github.com/storytold/vectorcraft#status), and say that their list of what works also counts parts a download can still lack. So it isn't in the steps. They also make Craft Anything, the tool we build with.
