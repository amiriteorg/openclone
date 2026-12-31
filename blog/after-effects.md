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
tried = "In Blender, four lines of text slid in and stopped where they should. We didn't try Friction."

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
does = "Put several pictures together into one"
full = { natron = "https://natron.readthedocs.io/en/rb-2.6/guide/compositing-merge.html", blender = "https://docs.blender.org/manual/en/5.2/compositing/introduction.html" }
note = "Both do it with boxes and lines instead of a stack of layers. That takes some getting used to."

[[steps]]
does = "Take away a green background"
full = { natron = "https://natron.readthedocs.io/en/rb-2.6/guide/compositing-keying.html", blender = "https://docs.blender.org/manual/en/5.2/compositing/types/keying/keying.html" }
note = "Natron has several ways, and explains which one is for what."

[[steps]]
does = "Cut a person out, or paint something away"
full = { kdenlive = "https://docs.kdenlive.org/en/effects_and_filters/video_effects/alpha_mask_keying/object_mask.html" }
part = { natron = "https://natron.readthedocs.io/en/rb-2.6/guide/compositing-rotopaint.html", blender = "https://docs.blender.org/manual/en/5.2/movie_clip/masking/introduction.html" }
note = "In Kdenlive you click on the person, and it finds them in every picture. In the other two you draw the outline yourself, and Natron can paint over what shouldn't be there. We found nothing open that fills the hole by itself."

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

Begin with **Blender**. It made all of this film: the workshop, the robot, the light, the words, and the sound under them. Only the label on the can comes from another program, **Inkscape**. If you only want titles and logos that move, take **Friction**, which is much smaller. If you work on filmed pictures, take **Natron**.

This time nobody clicked, not even the AI. It wrote the film as a program of LINES lines, and Blender carried that out. So this shows what Blender can do, and not how easy it is by hand. We wrote down what had to come out before we started. When the film was right, we made it once more from an empty folder, and measured that one with other software. We have no ties to the makers of Blender or Inkscape.

![A tin robot in profile, very close. A golden drop falls past its face, and both eyes follow it](/blog/after-effects/drop.webp "The drop is almost there.")

## One drop

The drop takes a second to fall, because the film shows it ten times slower than it would be. In every picture it is within OFF millimetres of the place where gravity would have it.

The rust isn't painted on. It follows a rule: a lot near the shoulder, little elsewhere, and none where there is oil. So we only had to let the oil spread, and the rust went by itself.

The can doesn't exist either, but you could make it. It's 66 millimetres wide, and its label would go around it once, to a hundredth of a millimetre. The label promises 350 millilitres. We measured the inside, and it holds 352.

![The label of the can, laid flat. Joint Oil No. 3. One drop. Not two](/blog/after-effects/label.webp "The whole label, drawn in Inkscape. Do not drink, unless you are a robot.")

## From night to evening

The first part had to be a cold night. Our plan said: at least a quarter more blue than red, in every picture. With blue light alone we got 14 to 19 of 100. The bricks are red, and the robot's eyes are yellow.

So we coloured the finished pictures, as you would in After Effects. Blender does that in the same go, with a few boxes joined by lines.

![The robot in the workshop. The night is brownish](/blog/after-effects/night-before.webp "Blue light only.")
![The same picture in cold blue](/blog/after-effects/night-after.webp "With the colours of the picture changed too.")

## What went wrong

- **The arm went through the body.** When the robot waved, its upper arm was inside the corner of its chest. We had looked at the pictures and seen nothing. Then a program looked for parts that touch, in all 360 pictures, and found it at once. Now the hinge sits 8 millimetres further out.
- **Its eyes were empty.** The two black pupils lay on the bench, next to its feet.
- **It danced in the air.** Both feet left the bench at the same time. Now it tips over the edge of one foot, like a toy that you wind up.
- **The tune had no end.** Its last note came after the last picture. Now everything keeps the same beat: the arm is up on the first one, and the last cut is on the fifth.

![The robot waves. A red circle shows where its arm goes into its body](/blog/after-effects/arm.webp "We put the mistake back in for this picture.")

## The usual work in After Effects, step by step

[steps]

## What you would miss

- **Your old projects.** We found no open program that opens a project from After Effects. Finish there what you have begun.
- **One program for everything.** In After Effects, titles, cutting out and colours are in one window. Here you learn Blender, or two smaller programs.
- **Speed.** Our Mac needed HOURS to draw 15 seconds. That is the price of real light and shadow. Flat titles are ready almost at once.

EffectCraft aims at all of After Effects in one program. Its page calls it [an alpha](https://github.com/storytold/effectcraft#where-it-stands), begun in October 2026, and doesn't recommend it for paid work yet. So it isn't in the steps. Its makers also make Craft Anything, the tool we build with.

## A first job for tonight

FIRST

## What is in the film

The robot, the can, the label and the words are ours. The tune and all other sounds are arithmetic: a squeak is a tone that sticks and slips 50 times a second. Nobody had listened to them when we wrote this, so judge for yourself. The vice, the toolbox, the other tools, the lamp, the bricks and the wood are from [Poly Haven](https://polyhaven.com/), and the letters are Bebas Neue.

Our test computers have no graphics card, so we drew this film on our own Mac, with an M3 Pro. The program that makes it is [on GitHub](https://github.com/amiriteorg/openclone/tree/main/tried/after-effects), with the measurements, and so is [the plan](https://github.com/amiriteorg/openclone/blob/main/tried/after-effects.toml).
