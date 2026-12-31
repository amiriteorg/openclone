+++
title = "Three Cogs: a small 3D game, made without Unity"
day = 2026-12-31
said = "An AI made this small game in Godot: a tin robot, a bridge, rain, and a chase through a maze. Here is what worked, what went wrong, and the open programs for each step."
picture = "/blog/unity/film.mp4"
about = "The whole game in 55 seconds. A tin robot runs over moonlit hills and a hanging bridge and past a campfire in the rain, escapes a rusty robot in a maze, and comes home with three cogs"

[[steps]]
does = "Get models and textures into the game"
full = { godot = "https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html", blender = "https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html", material-maker = "https://www.materialmaker.org/" }
note = "Make the model in Blender and save it as glTF, which Godot recommends. Material Maker makes surfaces such as rust and brick, and saves them for Godot. To paint on a model, look at [our test with ten painting jobs](/substance-painter/)."
tried = "All 47 parts of the robot came in at the right place. As an older kind of file, OBJ, it lost its mouth. We didn't use Material Maker."

[[steps]]
does = "Shape a landscape with a brush"
part = { gdevelop = "https://wiki.gdevelop.io/gdevelop5/objects/3d-terrain/sculpting-and-painting/" }
note = "Godot has no brush for this. GDevelop has one, but it comes from its community and is still listed as experimental. For Godot there is a free add-on, [Terrain3D](https://github.com/TokisanGames/Terrain3D). We tried neither."
tried = "In Godot we sank three huge balls into the ground. What sticks out is a hill."

[[steps]]
does = "Light a room"
full = { godot = "https://docs.godotengine.org/en/stable/tutorials/3d/global_illumination/using_lightmap_gi.html" }
note = "Godot works out once how the light bounces, and keeps it in a file."
tried = "Without it, 86 of 100 points in the picture were almost black. With it, none were."

[[steps]]
does = "Animate the characters"
full = { godot = "https://docs.godotengine.org/en/stable/tutorials/animation/animation_tree.html" }
note = "One number, the speed, mixes standing, walking and running. If a figure has to bend like a body, give it bones in [Blender](https://docs.blender.org/manual/en/latest/animation/introduction.html) first. Our robot is made of stiff parts and needs none."
tried = "When the robot walks or runs evenly, its feet don't slide at all. While it speeds up or slows down, they slide by less than 7 hundredths of a step."

[[steps]]
does = "Let things fall, swing and collide"
full = { godot = "https://docs.godotengine.org/en/stable/tutorials/physics/using_jolt_physics.html", gdevelop = "https://wiki.gdevelop.io/gdevelop5/behaviors/physics3d/" }
note = "Both use the same open physics program, Jolt."
tried = "In Godot, a bridge of 14 planks that swings when the robot runs over it, and the wall in the first job further down."

[[steps]]
does = "Write the rules in C#"
full = { godot = "https://docs.godotengine.org/en/stable/tutorials/scripting/c_sharp/c_sharp_basics.html", stride = "https://www.stride3d.net/" }
note = "For C# you need the .NET version of Godot, and such a game [can't become a web page](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html). Godot's own language, GDScript, has no such limit."
tried = "Our 32 lines are GDScript. We didn't try C#."

[[steps]]
does = "Make rules without code"
full = { gdevelop = "https://wiki.gdevelop.io/gdevelop5/events/" }
part = { godot = "https://docs.godotengine.org/en/stable/tutorials/animation/animation_tree.html" }
note = "In GDevelop you put rules together from ready-made conditions and actions. Godot had boxes and lines for this, but [took them out](https://godotengine.org/article/godot-4-will-discontinue-visual-scripting/) with version 4."
tried = "The three cogs and the door work in Godot without a line of code, with the trick above. We didn't try GDevelop."

[[steps]]
does = "Add music and sounds"
full = { godot = "https://docs.godotengine.org/en/stable/tutorials/audio/audio_streams.html", audacity = "https://www.audacityteam.org/", lmms = "https://lmms.io/" }
note = "LMMS is for making the music, and Audacity for cutting and cleaning sounds. Godot plays them, also from a place in the world, so that they get louder when you come near."
tried = "In the film, each ding comes when the number of cogs goes up. With the third one you hear the door open, long before you see it. We used only Godot."

[[steps]]
does = "Finish it for computers, phones and the web"
full = { godot = "https://docs.godotengine.org/en/stable/tutorials/export/exporting_projects.html", gdevelop = "https://wiki.gdevelop.io/gdevelop5/publishing/" }
note = "The web page needs a browser with WebGL 2."
tried = "We made a program for Linux and a web page in Godot, and played both to the end. We didn't try Windows, Mac or phones."

[[steps]]
does = "Bring it to a console"
note = "Godot can't do this by itself. W4 Games has versions of it for Nintendo Switch, Xbox Series X and S, and PlayStation 5, and other companies move your game for you. Godot's makers want to have [a way of their own](https://godotengine.org/consoles/) in 2027."
+++

Begin with **Godot**. The whole game in this film was put together in it, and 32 short lines of code were enough. If you never want to write a line, look at **GDevelop** first: we didn't try it, but its makers built it for that. Stay with Unity if your game has to come out on a console soon, or if one is already half finished there.

An AI built the game. It wrote down each click and each key, and a program did them in Godot's own window. The robot and the sounds were ours already, and all the rest was put together there. We wrote down what had to come out before Godot was started for the first time. When it was right, we built it once more from the beginning, and measured that one with other software. It was ten jobs, and [what came out of each one](/unity/) has its own page. We have no ties to the makers of Godot or GDevelop.

## A score that is really an animation

Three cogs lie on the way home. Touch one, and it disappears, and the number on the screen goes up. With the third one, the door opens. In Unity you can build that from boxes with lines between them, without code. We wanted to do it in Godot too, but Godot 4 has no such boxes for rules. It has some for animations.

So the score is an animation that nobody plays. It has four boxes: no cogs, one cog, two cogs, door opens. It stands still, and each cog pushes it on into the next box.

![Godot's window. Above, the front of a brick house with a closed door. Below, boxes with arrows from one to the next: no cogs, one cog, two cogs, door opens](/blog/unity/score.webp "The house while it was built. The boxes below its door are the score.")

It took four tries. First, all three cogs were gone, and the screen said "0 of 3 cogs". Then it was always one behind. Then it said "3 of 3", and the door stayed shut. The fourth time the door opened, warm light fell on the grass, and the robot walked in.

It works, but it's a trick. If you want to make many rules this way, take GDevelop, or learn the few lines.

## Rusty caught us

The rusty robot in the maze finds its own way. Godot makes a map of where it can walk, and 14 lines of code send it after you. In our test, the gate closed one metre in front of it. It turned round at once, and came from the other side. In all it ran 27 metres.

At first it only stood there. The map isn't made by itself: there is a button for it, Bake NavigationMesh, and we hadn't pressed it.

In the film, the robot follows keys that were planned to the split second. Afterwards we played the finished game by hand, and turned the last corner of the maze a moment too late. Rusty caught us. We woke up at the campfire, still with our three cogs, and had to go in again.

![Our robot runs towards a lit house. A red antenna and a rusty head stick into the picture from below](/blog/unity/rusty.webp "Right before the house. The red thing in front is Rusty's antenna.")

## What went wrong

- **It rained through the roof.** The drops stopped at the roof, but their splashes landed on the robot's head. A drop falls 40 centimetres from one picture to the next, so it was already below the roof when Godot noticed. We had the rain worked out 120 times a second, and made the splashes bounce.
- **The bridge was made of rubber.** Its 14 planks hang from 15 hinges, and one hinge opened by almost 3 centimetres. The bridge got so steep at its end that the robot was stuck in front of the last plank. Godot works out such things 60 times a second. Now it does so 120 times, and puts the hinges right more thoroughly each time. The robot may also climb steeper planks. No hinge opens by more than 1.5 centimetres now. And because a robot that you steer weighs nothing for Godot, a zone below its feet presses the planks down.
- **The copies forgot things.** We set up one cog and copied it twice. Each copy had lost a part of what happens when you touch it, and nothing on the screen said so. Now we copy first, and set up each cog afterwards.
- **Godot crashed.** It happened once, almost four hours into the final run. We opened it again, and every tab was back. Only the eight walls of a house were gone, because we hadn't saved them. We built them again and went on.

And the room in which the robot comes home was black at first. We had wanted to tick "Add UV2", which gives each wall a place to keep its light. But a small preview appeared at that moment and pushed all settings down, and we hit "Flip Faces". So the walls were inside out.

![A black room. The upper half of a tin robot hangs in the dark, next to a few bright edges](/blog/unity/room-before.webp "Our first try, with the walls inside out.")
![The same room in warm red light. The robot stands on wooden boards, and its shadow falls on the red wall](/blog/unity/room-after.webp "The same room, when the light was right.")

## The usual work in Unity, step by step

[steps]

By our count, Godot does seven of these ten steps, and part of one more. (In [our test](/unity/) it did eight of ten jobs. That is another list: the ten things that this game needed.) For the landscape you need an add-on, and for a console you need a company.

## What you would miss

- **Your old project.** [Unidot](https://github.com/V-Sekai/unidot_importer) is a free add-on that turns Unity's packages into scenes for Godot. Its page names only Godot 4.0 to 4.2, and says that you have to move scripts and shaders over by hand. We didn't try it. Finish in Unity what you have begun there.
- **Hills with a brush.** Our balls are fine for three round hills. We wouldn't build a valley with them.
- **One look everywhere.** Godot draws a web page in a simpler way than a program. In ours, the moon is a white hole, the fire is pale, and the rain doesn't splash.

## A first job for tonight

You'll build a wall, and throw a ball at it. You need no code for that. Get [Godot](https://godotengine.org/download/), the normal version and not the one with .NET. Ours was 4.8. Unpack it and open it.

In Godot, everything is in a list at the top left. To make a new thing, click on the one that it belongs to, press Ctrl and A, type a part of its name, and press Enter. That's what we mean by "make".

- **Begin.** Press Create New Project, and then Create. At the top left, choose 3D Scene. Now the list has a first line, Node3D.
- **The floor.** Make "csgbox". On the right, set the x and the z of Size to 20, and tick Use Collision, so that things can land on it.
- **One block.** Click Node3D and make "node3d". Press F2, and call it Tower. Make "rigid", which gives you a RigidBody3D, a thing that can fall. Make "mesh", a MeshInstance3D: the block you see. Click RigidBody3D again and make "collisionshape", a CollisionShape3D: the block that others bump into. In our Godot both were blocks at once. If Mesh or Shape is empty in yours, on the right, click there and choose BoxMesh or BoxShape3D.
- **A tower.** Click RigidBody3D again, and roll the mouse wheel back until there is room above the block. Hold Ctrl and pull the green arrow up by one step. The block now stands on the floor. Press Ctrl and D for a copy, and pull that up by one more step. Go on until there are five.
- **A wall.** Click Tower. Press Ctrl and D, hold Ctrl, and pull the red arrow one step to the right, away from the first tower. Go on until there are five towers.
- **The ball.** Click Node3D and make "rigid" and "mesh" again. On the right, press the arrow next to the little picture of the block, and choose SphereMesh. Set Radius to 1 and Height to 2. Click the empty field next to Material, and choose StandardMaterial3D. Open Albedo, click the white field, choose a colour, and press Enter.
- **Its other half.** Click the last RigidBody3D in the list and make "collisionshape". Press the arrow next to Shape, choose SphereShape3D, and set Radius to 1.
- **The push.** Click the last RigidBody3D again. Set Mass to 20. Open Linear, and set the z of Velocity to -20. Open Transform, and set Position to 2, 3 and 9.
- **The light.** Above the picture are a sun and a globe. Press the small arrow next to them. Set Azimuth to 150, or you'll see the dark side of the wall. Press Add Sun to Scene. The menu closes, so open it once more, and press Add Environment to Scene.
- **The camera.** Click the block in the middle of the wall, press F, and roll the wheel back until the whole wall is in the picture. Click Node3D and make "camera3d". Press Perspective, at the top left of the picture, and choose Align Transform with View.
- **Play.** Press the triangle at the top right, then Select Current, then Save. The ball comes from behind you.

![Godot with a grey wall in the middle. On the left the list of its parts, on the right a small picture of what the camera sees](/blog/unity/first-window.webp "Right before Play. The ball is behind us.")
![A mint ball flies into a grey wall, and the blocks burst apart](/blog/unity/first.webp "Ours. Change the Mass or the Velocity of the ball, and play again.")

We did this on Linux. Godot's manual says that a Mac takes Cmd instead of Ctrl. Our first ball was as big as one block, and only made a hole in the wall. That's why yours is twice as wide.

## What is in the game

The robot, the cogs, the music box and all other sounds are ours, made for tests like this one. The grass, rust, bricks, planks, plants, lantern and sky are from [Poly Haven](https://polyhaven.com/), where everything is free to use. The program for Linux has 121 MB, and the web page 77.

Our test computer has no graphics card. So Godot drew the film picture by picture, in 8 minutes, and the finished game ran in slow motion when we played it. We can't say how fast the game is on yours. All the clicks that build it are [on GitHub](https://github.com/amiriteorg/openclone/tree/main/tried/unity), with the measurements, and so is [the plan](https://github.com/amiriteorg/openclone/blob/main/tried/unity.toml). The finished game itself isn't there.
