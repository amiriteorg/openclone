+++
title = "One drop of oil: a commercial, made without After Effects"
day = 2026-12-31
said = "An AI made this 15-second commercial in Blender and Inkscape: a rusty tin robot, a can of oil, and one drop. Here is what worked, what went wrong, and the open programs for each step."
picture = "/blog/after-effects/film.mp4"
about = "A commercial of 15 seconds. On a workbench at night, a rusty tin robot can't lift its arm. One drop of oil falls on its shoulder, the lamp goes on, and it waves. Words: Joint Oil No. 3, for robots of a certain age"

[[steps]]
does = "Make titles and logos move"
full = { friction = "https://friction.graphics/", blender = "https://docs.blender.org/manual/en/5.2/video_editing/edit/montage/strips/text.html", synfig = "https://www.synfig.org/" }
note = "Friction is made for this. It bends letters and lines, and saves a film or a moving drawing for a website."
tried = "In Blender, five lines of text slid in and stopped where they should. We didn't try Friction."

[[steps]]
does = "Bring a character to life"
full = { blender = "https://docs.blender.org/manual/en/5.2/animation/introduction.html", synfig = "https://www.synfig.org/" }
note = "Blender does it in 3D, and Synfig with flat drawings that have bones."
tried = "Our robot tries, gets stuck, follows a drop with its eyes, and dances."

[[steps]]
does = "Build a scene in 3D"
full = { blender = "https://docs.blender.org/manual/en/5.2/render/introduction.html" }
note = "This is where Blender does more than After Effects."
tried = "The workshop, the can and the light. We drew all 360 pictures on one Mac."

[[steps]]
does = "Take away a green background, and put pictures together"
full = { natron = "https://natron.readthedocs.io/en/rb-2.6/guide/compositing-keying.html", blender = "https://docs.blender.org/manual/en/5.2/compositing/introduction.html" }
note = "Both do it with boxes and lines instead of a stack of layers. That takes some getting used to. Natron has several ways to take away the green, and explains which one is for what."

[[steps]]
does = "Cut a person out"
full = { kdenlive = "https://docs.kdenlive.org/en/effects_and_filters/video_effects/alpha_mask_keying/object_mask.html" }
part = { natron = "https://natron.readthedocs.io/en/rb-2.6/guide/compositing-rotopaint.html", blender = "https://docs.blender.org/manual/en/5.2/movie_clip/masking/introduction.html" }
note = "In Kdenlive you click on the person, and it can follow them through the clip. Check the outline afterwards. In the other two you draw it yourself."

[[steps]]
does = "Remove something from the picture"
part = { natron = "https://natron.readthedocs.io/en/rb-2.6/guide/compositing-rotopaint.html" }
note = "In Natron you paint over it, with a piece of the picture next to it. After Effects can fill the hole by itself. Open AI models can too, but we know them only as tools for researchers, and tried none."

[[steps]]
does = "Follow something that moves"
full = { blender = "https://docs.blender.org/manual/en/5.2/movie_clip/tracking/introduction.html", natron = "https://natron.readthedocs.io/en/rb-2.6/guide/compositing-tracking.html" }
note = "Natron pins a picture to a moving thing. Blender also works out how the camera moved, so that a 3D thing can stand in your film."

[[steps]]
does = "Get the colours right"
full = { blender = "https://docs.blender.org/manual/en/5.2/compositing/types/color/adjust/index.html", natron = "https://natron.readthedocs.io/en/rb-2.6/guide/compositing-color.html" }
note = "For the colours of a whole film with many cuts, look at [our article about Premiere](/blog/premiere/)."
tried = "It made our night blue. Further up you can compare."

[[steps]]
does = "Let formulas do the work"
full = { friction = "https://friction.graphics/documentation/expressions.html", blender = "https://docs.blender.org/manual/en/5.2/animation/drivers/introduction.html", natron = "https://natron.readthedocs.io/en/rb-2.6/guide/compositing-exprs.html" }
note = "Friction takes the language of After Effects' formulas, JavaScript. Blender and Natron take Python. Don't expect old formulas to run as they are."

[[steps]]
does = "Make a template that others fill in"
part = { kdenlive = "https://docs.kdenlive.org/en/titles_and_graphics/titles/titles.html" }
note = "Its titles can have a gap for a name, which you fill in for each clip. That is far from a template with sliders and colours."
+++

Begin with **Blender**. It drew every picture of this film, wrote the words over them and put the sound below. Only the label on the can went through another program, **Inkscape**. If you only want titles and logos that move, take **Friction**, which is much smaller. If you work on filmed pictures, take **Natron**.

This time nobody clicked, not even the AI. It wrote the film as a program of about 1,100 lines, and Blender carried that out. So this shows what Blender can do, and not how easy it is by hand. We wrote down what had to come out before we started. When the film was right, we made it once more from an empty folder, and measured that one with other software. We have no ties to the makers of Blender or Inkscape.

![A tin robot in profile, very close. A golden drop falls past its face, and both eyes follow it](/blog/after-effects/drop.webp "The drop is almost there.")

## One drop

The drop falls for almost a second, because the film shows it ten times slower than it would be. We measured its lower edge in the 20 pictures before it lands. In 19 of them it was never more than 0.46 millimetres from the place where gravity would have it. In the last one, our program found 0.77. There a reflection runs from the drop into the shoulder, and the program took it for the drop. So we measured the shape in Blender too, and in all 20 pictures it was off by about a quarter of a millimetre at most.

The rust isn't painted on. It follows a rule: a lot near the shoulder, little elsewhere, and none where there is oil. So we only had to let the oil spread, and the rust went by itself.

The can doesn't exist either, but you could make it. It's 66 millimetres wide, and its label is 207.35 millimetres long: just enough to go around once. The label promises 350 millilitres. We measured the inside, and it holds 352.

![The label of the can, laid flat. Joint Oil No. 3. One drop. Not two](/blog/after-effects/label.webp "The whole label, as Inkscape saved it. Do not drink, unless you are a robot.")

## From night to evening

The first part had to be a cold night. Our plan said: at least a quarter more blue than red, in every picture. With blue light alone we got 14 to 19 percent more. The bricks are red, and the robot's eyes are yellow.

So we coloured the finished pictures, as you would in After Effects. Blender does that in the same go, with a few boxes joined by lines.

Our plan also wanted warm light after the oil. It comes a second later than the drop, because somebody has to switch on the lamp first.

![The robot in the workshop. The night is brownish](/blog/after-effects/night-before.webp "Blue light only.")
![The same picture in cold blue](/blog/after-effects/night-after.webp "With the colours of the picture changed too.")

## What went wrong

- **The arm went through the body.** When the robot waved, its upper arm was inside the corner of its chest. We had looked at the pictures and seen nothing. Then a program looked for parts that touch, in all 360 pictures, and found it at once. Now the hinge sits almost 8 millimetres further out.
- **Its eyes were empty.** The two black pupils lay on the bench, next to its feet.
- **It danced in the air.** Both feet left the bench at the same time. Now it tips over the edge of one foot, like a toy that you wind up, and that foot touches the bench in every picture.
- **The drop sank into the shoulder.** Before it falls, it hangs 8 millimetres below the spout. We had begun our sum at the spout itself, so the drop was there two pictures before the plop. An AI from another company looked through our film and found it.
- **The oil looked like clear glass.** We had turned the flat drop inside out, so the light came in the wrong way.
- **The tune had no end.** Its last note came after the last picture. Now everything keeps the same beat: the arm is up on the first one, and the last cut is on the fifth.

![The robot waves. A red circle shows where its arm goes into its body](/blog/after-effects/arm.webp "We put the mistake back in for this picture.")

## The usual work in After Effects, step by step

[steps]

## What you would miss

- **Your old projects.** Finish them where you began them. [Glaxnimate](https://invent.kde.org/graphics/glaxnimate/-/blob/master/CHANGELOG.md) says that it opens them, but it's made for flat drawings that move. We didn't try it.
- **One program for everything.** In After Effects, titles, cutting out and colours are in one window. Here you learn Blender, or two smaller programs.
- **Speed.** Our Mac needed more than three hours to draw 15 seconds. Words over a film are quick: the 8 seconds you make below were ready in 7, on a computer without a graphics card.

EffectCraft aims at all of After Effects in one program. Its page calls it [an alpha](https://github.com/storytold/effectcraft#where-it-stands), begun in October 2026, and doesn't recommend it for paid work yet. So it isn't in the steps. Its makers also make Craft Anything, the tool we build with.

## A first job for tonight

You'll let words slide into a film of your own. Take a short one from your phone, and copy it to your computer. Get [Blender](https://www.blender.org/download/). Ours was 5.3.

- **Begin.** Start Blender and press Continue. Choose File, New, and Video Editing. Your work happens in the lower half, where time runs from left to right. Above it you see the picture.
- **Your film.** In the lower half, choose Add and Movie. Find your film, and press Add Movie Strip. Now it hangs on the mouse. Move to the left until it begins at the blue line, and click. If your phone was upright, press the printer icon on the right, and set Resolution X to 1080 and Y to 1920.
- **The words.** In the lower half, choose Add and Text, and click to drop it above your film. Keep the mouse there and press the Home key, and you see all of it. On a small Mac keyboard, that is Fn and the left arrow. The text is short: pull its right end until it's as long as you like.
- **What they say.** Click on the row of seconds, so that the blue line stands in the middle of the text. Now you see it in the picture. On the right, press the orange icon with the name Strip. Write your words in the field, and set Size to 130.
- **Where they stop.** Put the blue line about a second after the text begins. On the right, under Transform, press the small dot next to Position X. It turns into a diamond, and Blender remembers that the words are in the middle at that moment.
- **Where they come from.** Put the blue line at the beginning of the text. Set Position X to -2000, and press the dot again. The words are gone, because they wait outside the picture. Now play it with the triangle below the picture: the words come in from the left, and stop.
- **Save it.** The name of your film's strip ends with a number, such as 195. That's how many pictures it has. Press the printer icon, and write that number in the field End. Below it is a field with a folder icon. Press the icon, choose your folder for videos, and press Select File. At the top, choose Render and Render Animation. When it has counted to the end, your film is there.

![Blender. In the lower half, a brown bar with words above a blue bar with a film. In the picture, the words Good night, Europe come in from the left](/blog/after-effects/first-window.webp "The words on their way in. The blue line shows which moment you see.")
![Position X says -2000 px, and the dot next to it is a white diamond](/blog/after-effects/first-dot.webp "Position X at the beginning, after the dot became a diamond.")

![Europe at night, from space. The words Good night, Europe slide in](/blog/after-effects/first.webp "Ours, over a piece of the film from our article about Premiere.")

We did this on Linux, with the mouse and the keyboard. Blender looks the same on Windows and on a Mac.

## What is in the film

The robot, the can, the label and the words are ours. The tune and all other sounds are arithmetic, done by Python: a squeak is a tone that sticks and slips dozens of times a second. An AI can't hear them, so judge for yourself. FFmpeg made the smaller copy of the film for this page. The vice, the toolbox, the other tools, the lamp, the bricks and the wood are from [Poly Haven](https://polyhaven.com/), and the letters are Bebas Neue.

Our test computers have no graphics card, so we drew this film on our own Mac, with an M3 Pro. The program that makes it is [on GitHub](https://github.com/amiriteorg/openclone/tree/main/tried/after_effects), with the measurements, and so is [the plan](https://github.com/amiriteorg/openclone/blob/main/tried/after-effects.toml).
