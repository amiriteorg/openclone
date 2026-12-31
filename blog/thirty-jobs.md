+++
title = "Thirty jobs from paid programs, done in open ones"
day = 2026-12-29
said = "An AI did real Photoshop, Substance Painter and Maya jobs in six open programs. Of 60 tries, 44 came out as we had asked, 16 in part, and none failed completely."
picture = "/maya/walk-result-blender.webp"
about = "A green tin robot walks along a wooden pier at night, past a row of lamps. Made in Blender"
+++

"There's a free program that does the same" is easy to say and hard to check. So for three kinds of expensive software we stopped reading about the free programs, and used them.

## What we did

For each paid program we picked ten jobs that its own maker advertises, like cutting out an animal with fur or pouring water into a glass. We wrote down what had to come out before we opened anything. Then an AI did the jobs in the open programs' own windows, with mouse, keyboard and pen. Other software measured the files.

- **[Photoshop](/photoshop/):** PhotoCraft did nine of the ten jobs as we had asked, GIMP six and Krita five.
- **[Substance Painter](/substance-painter/):** TextureCraft did nine and ArmorPaint five.
- **[Maya, 3ds Max and Cinema 4D](/maya/):** Blender did all ten.

One thing you should know: the makers of PhotoCraft and TextureCraft, the winners of the first two, also make the tool we build software with. So all the pictures are on those pages, and you can judge for yourself.

## Fur is still hard

All three photo programs had to cut the same fox out of the same photo. From far away, all three look fine. Enlarged, each one has a flaw.

![The fox's fur cut out in GIMP, with a thin grey rim](/photoshop/cut-out-near-gimp.webp "GIMP leaves a thin grey rim.")
![The fox's fur cut out in Krita, with smeared edges](/photoshop/cut-out-near-krita.webp "Krita smears the dark edge of the ears.")
![The fox's fur cut out in PhotoCraft, with a thin dark rim](/photoshop/cut-out-near-photocraft.webp "PhotoCraft leaves a thin dark rim.")

PhotoCraft even has a tool made for fine hair. In the version we tried, it did nothing.

## The right settings take patience

Blender did everything we asked, but not at once. The water needed five tries. The blanket needed more than ten, because at first it never lay still. We made the air thicker and the steps finer, and then it came to rest after 17 seconds.

![A checked blanket falls over the tin robot and hangs in folds](/maya/cloth-result-blender.webp "The blanket that finally lay still.")

Someone who knows Blender well would probably get there sooner. We haven't tried the paid programs, so we can't say if they are easier.

## Two mistakes were ours

**A lost key press.** Our AI typed faster than ArmorPaint reads its keyboard. The grain of the robot's rubber should have been 60, and became 2560. We didn't notice, and put the pictures online. A second run showed it, and we replaced 13 of them the next day.

**A robot without a mouth.** In two of the Blender jobs we moved the robot into a new scene, and its mouth and its holes stayed behind. Each picture looked fine on its own. We saw it only when we put all of them next to each other, before the page went online.

Now our AI waits until the program has seen each key. And before a page goes online, we compare the same details in all its pictures.

## What this means for you

- **Look at your job, not at the score.** Krita came last with Photoshop jobs. But it is made for painting, and there it did what we asked.
- **Try your own files first.** That was a weak spot. Only PhotoCraft kept everything in a Photoshop file, and neither painting program for 3D models could read the textures inside a GLB file.
- **We can't tell you how fast they are.** Our machine has no graphics card, so that would be unfair to all of them.

An AI did the tests and wrote this article. [Every step is on GitHub](https://github.com/amiriteorg/openclone/tree/main/tried), so you can do it again. If you know a better way to do one of these jobs, [tell us](https://github.com/amiriteorg/openclone/issues), and we'll try it.
