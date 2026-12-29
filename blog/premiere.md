+++
title = "What people do in Premiere, and the open programs for each step"
day = 2026-12-29
said = "Adobe's video editor is for films, adverts, interviews and YouTube videos. Here is that work in ten steps, with the open programs for each one."

[[steps]]
does = "Sort the footage, and edit a light copy of it"
full = { kdenlive = "https://docs.kdenlive.org/en/project_and_asset_management/project_settings.html", shotcut = "https://www.shotcut.org/features/" }
note = "Both make small stand-ins of large files, and use the real ones again for the finished film."

[[steps]]
does = "Cut, and switch between cameras"
full = { kdenlive = "https://docs.kdenlive.org/en/cutting_and_assembling/editing.html" }
part = { shotcut = "https://www.shotcut.org/roadmap/" }
note = "In Kdenlive you play all cameras at once and click on the one you want. Shotcut can cut, and has several cameras on its plan."

[[steps]]
does = "Cut an interview by its words"
full = { kdenlive = "https://docs.kdenlive.org/en/effects_and_filters/speech_to_text.html" }
note = "It writes down what is said. You select the sentences you want, and it puts those clips on the timeline."

[[steps]]
does = "Get the colours right"
full = { shotcut = "https://www.shotcut.org/features/" }
part = { kdenlive = "https://docs.kdenlive.org/en/effects_and_filters/video_effects/color_image_correction.html" }
note = "Good cameras record 10-bit colour. Shotcut keeps it from start to finish. In Kdenlive it is [still on the plan](https://kdenlive.org/roadmap/)."

[[steps]]
does = "Clean the voices, and lower the music under them"
full = { shotcut = "https://www.shotcut.org/features/", ardour = "https://ardour.org/features.html" }
part = { kdenlive = "https://kdenlive.org/news/releases/26.12.0/", audacity = "https://support.audacityteam.org/repairing-audio/noise-reduction-removal" }
note = "Kdenlive lowers the music by itself since 15 December 2026. Audacity removes noise. Ardour is for mixing a whole film, with the picture running along."

[[steps]]
does = "Make captions from what is said"
full = { kdenlive = "https://docs.kdenlive.org/en/effects_and_filters/speech_to_text.html", shotcut = "https://www.shotcut.org/features/", subtitle-edit = "https://subtitleedit.github.io/subtitleedit/features/speech-to-text.html" }

[[steps]]
does = "Add titles and moving graphics"
full = { kdenlive = "https://docs.kdenlive.org/en/titles_and_graphics/titles/titles.html", shotcut = "https://www.shotcut.org/features/", friction = "https://friction.graphics/" }
note = "Kdenlive has templates for titles, and Shotcut comes with a small program for drawings that move. Friction does only that, and more of it."

[[steps]]
does = "Cut a person out, and follow them"
full = { kdenlive = "https://docs.kdenlive.org/en/effects_and_filters/video_effects/alpha_mask_keying/object_mask.html" }
part = { natron = "https://github.com/NatronGitHub/Natron", shotcut = "https://www.shotcut.org/features/" }
note = "You click on the person, and Kdenlive finds them in every picture. It needs an extra download first."

[[steps]]
does = "Let the client comment on the film"
full = { clapshot = "https://github.com/elonen/clapshot" }
note = "People write and draw on the picture in their browser. You run it on your own server."

[[steps]]
does = "Open a Premiere project"
part = { kdenlive = "https://docs.kdenlive.org/en/user_interface/menu/file_menu.html" }
note = "We found no open editor that reads Premiere's own files. But Premiere can now [save its cuts as OpenTimelineIO](https://community.adobe.com/announcements-732/now-released-otio-import-and-export-311699), and Kdenlive opens that: tracks, clips and markers. Its manual says nothing about effects or colours."
+++

## Where to begin

**Kdenlive** does six of the ten steps, and part of three more, so try that first. Take version 26.12 or later: it [closes two security holes](https://kdenlive.org/news/releases/26.12.0/) in opening projects from other people. If your camera records 10-bit colour, take **Shotcut**.

One program doesn't have to do it all. You can cut in Kdenlive, and take the sound to Ardour for a whole film, or to Audacity for a quick clean-up.

## What you would miss

- **Your old projects.** The cuts can come along, but don't count on the rest. Finish what you've started in Premiere, and begin the next film in the new program.
- **Speed with large files.** Kdenlive doesn't use the graphics card for everything yet. That is on its plan too.
- **After Effects next door.** Friction and Natron each do a part of what it does.

FilmCraft aims at all of this in one program. Its page says it's [in development](https://getartcraft.com/apps/filmcraft), so it isn't in the steps. Its makers also make Craft Anything, the tool we build with.
