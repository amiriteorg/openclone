+++
title = "A steam engine that fits in a hand, designed without SolidWorks"
day = 2026-12-31
said = "An AI designed a small steam engine in FreeCAD: seven parts that move, a strength check, a drawing for the workshop, and the instructions for a milling machine. Here is what worked, what went wrong, and the open programs for each step."
picture = "/blog/solidworks/engine.webp"
about = "A small steam engine on a wooden board, turning. A red flywheel and a steel crank turn, a brass cylinder swings on a green frame, and its piston goes in and out."

[[steps]]
does = "Draw a part with exact sizes"
full = { freecad = "https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/PartDesign_Workbench.md" }
part = { solvespace = "https://solvespace.com/features.pl", dune3d = "https://github.com/dune3d/dune3d#readme", chili3d = "https://github.com/xiangechen/chili3d#readme" }
note = "You draw a flat outline, type its sizes, and give it a depth. The other three are smaller programs. Chili3D runs in your browser."
tried = "Seven parts. Every hole and pin has the size and the place we had planned, to a hundredth of a millimetre."

[[steps]]
does = "Put the parts together, and let them move"
full = { freecad = "https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/Assembly_Workbench.md" }
part = { solvespace = "https://solvespace.com/features.pl" }
note = "You say where a part turns, where it slides and what is fixed. Then you turn one part, and the others follow."
tried = "In 24 places of one turn, no part was more than 0.002 millimetres from where it belongs."

[[steps]]
does = "Find parts that hit each other"
part = { solvespace = "https://solvespace.com/features.pl", freecad = "https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/Part_Common.md" }
note = "SolveSpace has a check for the whole machine. In FreeCAD we found none: you pick two parts, and ask for the piece that they share."
tried = "FreeCAD measured both of our planted mistakes right. But we had to know which parts to ask about."

[[steps]]
does = "Change one size, and let the rest follow"
full = { freecad = "https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/Std_VarSet.md", openscad = "https://openscad.org/about.html" }
note = "In FreeCAD you give a number a name, and use it in other sizes. In OpenSCAD you write the whole part as text, like a small program."
tried = "One number made the crank longer. The piston, the disc and both steam holes followed."

[[steps]]
does = "Check that it's strong enough"
full = { freecad = "https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/FEM_Workbench.md" }
note = "You choose the material, say where the part is held, and push. FreeCAD hands the sums to CalculiX, another open program."
tried = "With ten kilos against it, our frame bends 0.112 millimetres. A formula from school says 0.113."

[[steps]]
does = "Make the drawing for the workshop"
full = { freecad = "https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/TechDraw_Workbench.md" }
tried = "One sheet with eleven measures, all of them right. On the paper the frame is 39.99 millimetres wide, and it should be 40."

[[steps]]
does = "Write the instructions for a milling machine"
full = { freecad = "https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/CAM_Workbench.md" }
part = { solvespace = "https://solvespace.com/features.pl" }
note = "This is for flat work: holes, pockets and outlines. Its makers say that most of these tools can't follow a shape that curves every way."
tried = "Four holes and one outline. A program of ours followed the file, and every cut was in its place. No real machine has tried it."

[[steps]]
does = "Make a picture for the customer"
full = { blender = "https://docs.blender.org/manual/en/latest/render/cycles/index.html" }
note = "FreeCAD saves the parts, and Blender gives them paint, metal and light."
tried = "The engine on top of this page, one full turn in 72 pictures."

[[steps]]
does = "Fold a part from sheet metal"
part = { freecad = "https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/SheetMetal_Workbench.md" }
note = "It needs an add-on that others make. That one folds a plate, and unfolds it again into the flat piece you have to cut."

[[steps]]
does = "Open a file from SolidWorks or Fusion"
part = { freecad = "https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/Import_Export.md" }
note = "Ask for a STEP file, which FreeCAD opens. The files that SolidWorks and Fusion save for themselves aren't on its list. A few people make add-ons for them. We haven't checked those yet."
+++

Begin with **FreeCAD**. It drew the seven parts of this engine, turned it, tested it, and wrote the drawing and the file for the milling machine. Add **Blender** when you want a picture like the one on top. Stay with SolidWorks or Fusion if other people send you their files every day, because those aren't among [the files that FreeCAD opens](https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/Import_Export.md).

An AI did all of this with mouse and keyboard, in the windows a person would use. We wrote down what had to come out before we started, did everything twice, and measured the last result with other software. Nobody has built the engine yet, so we don't know how well it runs. We have no ties to the makers of either program.

## How it works

It's about the simplest steam engine there is. The cylinder hangs on a pin and swings. When it leans to one side, a small hole in it meets the hole in the frame that brings the steam. When it leans to the other side, it meets the hole that lets the steam out. So it needs no valves.

![FreeCAD's window with the engine. On the left is a list of its parts, and below that its six numbers](/blog/solidworks/numbers.webp "FreeCAD 26.3. The six numbers at the lower left steer the engine: change one, and the parts follow.")

We drew it with a crank of 8 millimetres, and then typed 10. The pin, the disc, the piston and both steam holes moved to their new places. Nothing was drawn again.

## Two mistakes, put in on purpose

We made the flywheel too large and the piston too long. FreeCAD turned the engine all the same, with the wheel going through the wood, and said nothing.

![The engine cut open. The top of the piston is inside the end of the cylinder, and the bottom of the wheel is inside the board. Both places are red](/blog/solidworks/clash-before.webp "With our two mistakes, cut open by a program of ours. In the red places there are two parts at once.")
![The same cut, with space above the piston and below the wheel](/blog/solidworks/clash-after.webp "With the right numbers.")

You have to ask. Pick two parts, press Intersection in the Part tools, and you get the piece that they share. FreeCAD gave the wheel 317.25 cubic millimetres of wood, and our plan said 317.3. The piston is harder to catch: it only hits when it's near the top. An eighth of a turn later, the same question finds nothing. So turn the machine, and ask again.

## Ten kilos against the frame

![The frame, bent far to the front, in colours from blue at the bottom to red at the top](/blog/solidworks/bent.webp "The bend is shown 80 times as large as it is.")

The frame is a plate of aluminium, 8 millimetres thick, held at the bottom. We pushed against the hole of the upper pin with the weight of ten kilos. It moves 0.11 millimetres, about as much as a sheet of paper is thick. A formula from school gives nearly the same, and that is a good habit: do a rough sum first, then ask the program.

## For the workshop

![A sheet of paper with the frame from the front and from the side, and eleven measures](/blog/solidworks/sheet.webp "The drawing. Printed on A4, the frame has its real size.")
![A grey plate. A milling cutter drills four holes, and then goes around the outline until the frame is cut out](/blog/solidworks/milling.webp "FreeCAD shows the cutting before you send it to a machine.")

This is the same frame twice: a person reads the drawing, and a milling machine reads the file. Don't send such a file without somebody who knows the machine. In ours, the frame comes loose at the very end, and [FreeCAD's manual warns](https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/CAM_DressupTag.md) that a loose part can fly off. It has a tool that leaves small bridges to hold it. We didn't use it.

## What went wrong

- **The piston lost its head.** We drew the rod exactly as thick as the ring at its foot is wide. The preview showed the head on top. We pressed OK, and it was gone, without a message. A thinner rod kept it. So look at the part after every OK.
- **The wrong tool.** Each new step for the milling machine takes the tool of the step before. Our cut around the frame would have been done with the 2.5 millimetre drill. Look at the tool every time.
- **Measured from the edge.** The first drawing said 71.5 instead of 74, because the number ended at the edge of the hole. Switch on Arc Center Marks for the drawing, and you can measure from the middle.

![The piston in FreeCAD's preview, with a green head on top of its rod](/blog/solidworks/head-preview.webp "The preview.")
![Only the ring and the rod. The head is gone](/blog/solidworks/head-ok.webp "After OK.")

## A first job for tonight

Get [FreeCAD](https://www.freecad.org/download/), and open [our engine](/blog/solidworks/engine.FCStd).

- **Give it a longer crank.** Click on VarSet in the list on the left. The six numbers show below it. Double-click on the one next to crank, and type 10.
- **Let it run.** Double-click on Assembly. Click on the small arrow in front of Simulations, and double-click on Simulation. Press Generate, and then the green arrow that points to the right.
- **Break it.** Press OK, and make the wheel 72. Now it goes through the wood, and nobody tells you.

![FreeCAD with the engine in the middle of a turn. On the right are the buttons that make it run](/blog/solidworks/first.webp "Ours, after the first two. The red line says that the parts hold each other more than they need to. That does no harm here.")

Take [the drawing](/blog/solidworks/frame.pdf) too. Every click is [on GitHub](https://github.com/amiriteorg/openclone/tree/main/tried/solidworks), with the plan and the measurements.

## The usual work in SolidWorks, step by step

[steps]

If you'd rather write a part than draw it, try **OpenSCAD**. For small parts, **SolveSpace** may be all you need, and it's the one with a check for parts that hit each other.

## What you would miss

- **Your old files.** Save them as STEP while you still have SolidWorks or Fusion. The shapes come along, but not the numbers and sketches behind them.
- **A check while it moves.** SolidWorks can [look for parts that hit each other](https://help.solidworks.com/2019/english/SolidWorks/motionstudies/t_detecting_interference_motion.htm) during a whole turn. In FreeCAD you ask for each pair and each position.
- **Round edges without worry.** They worked on our board. But FreeCAD's manual says that rounding an edge [can crash the program](https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/PartDesign_Fillet.md#known-issues), and advises to do it last.

**SolidCraft** aims at all of this in one program, and you can already download it. [Its page](https://github.com/tangency-labs/solidcraft#features) lists sheet metal and a check for parts that hit each other. But its code has only been public since October, and we haven't tried it, so it isn't in the steps.
