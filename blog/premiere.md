+++
title = "One night above the Earth, cut without Premiere"
day = 2026-12-29
changed = 2026-12-31
said = "An AI made this one-minute film in Kdenlive, with a voice, music, colours and captions. Here is what worked, what went wrong, and the open programs for each step."
picture = "/blog/premiere/film.mp4"
about = "A one-minute film. The Earth at night, seen from the Space Station: city lights, thunderstorms, the green aurora and a sunrise"

[[steps]]
does = "Sort the footage, and edit a light copy of it"
full = { kdenlive = "https://docs.kdenlive.org/en/project_and_asset_management/project_settings.html", shotcut = "https://www.shotcut.org/features/" }
note = "Both make small stand-ins of large files, and use the real ones again for the finished film."
tried = "Kdenlive's copy of one clip had 17 MB instead of 64. The finished film was made from the large one."

[[steps]]
does = "Cut, and switch between cameras"
full = { kdenlive = "https://docs.kdenlive.org/en/cutting_and_assembling/editing.html" }
part = { shotcut = "https://www.shotcut.org/roadmap/" }
note = "In Kdenlive you play all cameras at once and click on the one you want. Shotcut can cut, and has several cameras on its plan."
tried = "All ten cuts are on the exact picture we had planned, in both programs. We had only one camera."

[[steps]]
does = "Cut an interview by its words"
part = { kdenlive = "https://docs.kdenlive.org/en/effects_and_filters/speech_to_text.html" }
note = "It writes down what is said. You select the sentences you want, and it puts those clips on the timeline."
tried = "It took out all three mistakes that we had planted. It also cut off the ends of words, and we had to pull those out again by hand."

[[steps]]
does = "Get the colours right"
full = { shotcut = "https://www.shotcut.org/features/" }
part = { kdenlive = "https://docs.kdenlive.org/en/effects_and_filters/video_effects/color_image_correction.html" }
note = "Many cameras record 10-bit colour. Shotcut keeps it, once you have set it to. In Kdenlive it is [still on the plan](https://kdenlive.org/roadmap/), and works only in part."
tried = "Both took away four fifths of a colour mistake. But in most of Kdenlive's 10-bit presets that we tried, the clip came out black."

[[steps]]
does = "Clean the voices, and lower the music under them"
full = { shotcut = "https://www.shotcut.org/features/", ardour = "https://ardour.org/features.html" }
part = { kdenlive = "https://kdenlive.org/news/releases/26.12.0/", audacity = "https://support.audacityteam.org/repairing-audio/noise-reduction-removal" }
note = "Kdenlive lowers the music by itself since 15 December 2026. Audacity removes noise. Ardour is for mixing a whole film, with the picture running along."
tried = "Audacity made hum and hiss 18 decibels quieter. Kdenlive lowered the music by 8.5 under the voice. Two seconds after the last word it was almost back."

[[steps]]
does = "Make captions from what is said"
full = { shotcut = "https://www.shotcut.org/features/", subtitle-edit = "https://subtitleedit.github.io/subtitleedit/features/speech-to-text.html" }
part = { kdenlive = "https://docs.kdenlive.org/en/effects_and_filters/speech_to_text.html" }
note = "We tried only Kdenlive. Whichever you take, read the end of the captions."
tried = "Kdenlive had every word right, but some captions came up to 1.0 seconds early or late. At the end it made up a sentence."

[[steps]]
does = "Add titles and moving graphics"
full = { kdenlive = "https://docs.kdenlive.org/en/titles_and_graphics/titles/titles.html", shotcut = "https://www.shotcut.org/features/", friction = "https://friction.graphics/" }
note = "Kdenlive has templates for titles, and Shotcut comes with a small program for drawings that move. Friction does only that, and more of it."
tried = "The title in the film is from Kdenlive. It moves up and fades out before the first caption."

[[steps]]
does = "Cut a person out, and follow them"
full = { kdenlive = "https://docs.kdenlive.org/en/effects_and_filters/video_effects/alpha_mask_keying/object_mask.html" }
part = { natron = "https://github.com/NatronGitHub/Natron", shotcut = "https://www.shotcut.org/features/" }
note = "You click on the person, and Kdenlive looks for them in every picture. It needs an extra download first. We didn't try it."

[[steps]]
does = "Let the client comment on the film"
full = { clapshot = "https://github.com/elonen/clapshot" }
note = "People write and draw on the picture in their browser. You run it on your own server."

[[steps]]
does = "Open a Premiere project"
part = { kdenlive = "https://docs.kdenlive.org/en/user_interface/menu/file_menu.html" }
note = "We found no open editor that reads Premiere's own files. But Premiere can now [save its cuts as OpenTimelineIO](https://community.adobe.com/announcements-732/now-released-otio-import-and-export-311699), and Kdenlive opens that: tracks, clips and markers. Its manual says nothing about effects or colours."
tried = "We wrote such a file ourselves. All cuts were in the right place, but the last of eleven clips showed the wrong part."
+++

Begin with **Kdenlive**. It made this film, and only the voice was cleaned in another program, **Audacity**. Take **Shotcut** if your camera records 10-bit colour: further down you see why. Stay with Premiere for the films you have already started there, because we found no way to bring more than their cuts along.

An AI did the editing with mouse and keyboard, in the windows a person would use. Scripts had prepared the clips and the voice. We wrote down what had to come out before we started. When the film was right, we made it once more from the beginning, and measured that one with other software. We have no ties to the makers of Kdenlive, Shotcut, Audacity or Kokoro.

![Kdenlive's window. Below, the clips, the voice and the music stand in rows. On the right, three colour wheels](/blog/premiere/kdenlive.webp "The film in Kdenlive 26.12.")

One clip was far too blue and too dark, because we had spoiled it on purpose. Kdenlive's colour wheels took away four fifths of the mistake. We knew what was wrong with it, so that was easier for us than it will be for you.

![The Earth at night, too blue and too dark](/blog/premiere/colour-before.webp "Before.")
![The same picture with grey clouds and yellow city lights](/blog/premiere/colour-after.webp "After the colour wheels in Kdenlive.")

## A first job for tonight

Get [Kdenlive](https://kdenlive.org/download/) and take any short clip. You'll cut off its end and save the rest as a new film. The clip itself stays as it is.

- **Bring it in.** Choose Start Editing. Double-click in the empty list at the top left, and choose your clip. If Kdenlive asks to switch to the clip's profile, press Switch.
- **Put it on the row V1.** Drag it from the list down to V1, all the way to the left. If there is a gap, the film begins black.
- **Cut off the end.** Above the rows are the times. Click there, where the good part ends. Press Shift and R, and the clip is in two parts. Click the second one, and press Delete.
- **Save the film.** Press Render at the top, and then Render to File. It goes into your folder Videos, as untitled.mp4.

![Kdenlive with one clip on the row V1, cut in two](/blog/premiere/first.webp "Ours after Shift and R, with nine seconds of the aurora. We did this on Linux, and saving took a second.")

## The first voice was annoying

Our first film had another computer voice, one of Piper's. Every word was there, the hum was 18 decibels quieter and the sound was as loud as it should be, so it passed every check of the sound. Then somebody listened to it, and found the voice really annoying.

They were right. A quarter of the voice's sound was up where an "s" hisses, and in one sentence it was more than half. We had never measured that.

So 18 other voices read the same text. They came from two other open programs, and four were mixes. Then more programs judged them: three guessed how good each one sounds to people, and one wrote down what it heard. We mixed two voices of [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M), slowed them down, and took away some treble in Audacity. Now the hissing part is 2 of 100, and the program that writes down what it hears still gets every word with the music on.

On paper that's much better. But no program can tell you if you'll like it, and nobody had listened to the new voice when we wrote this. So judge for yourself, and let somebody listen to your own film before you publish it.

## What went wrong

- **It made up the end.** Kdenlive writes captions by listening. We gave it the voice alone, and it had every word right. But after the last word it went on. For the film above, it wrote: "They we go, ahh oh sts Thank you." For the version before, it was: "The NASA merriment is an official writer, Taiwan, and you can see a new hunt." It's something else each time. Read the last captions before you publish.
- **Cutting by words bites.** You mark a sentence in the text, press delete, and it's gone from the film. But all seven pieces lost the end of their last word, most of them 0.1 to 0.4 seconds. One lost 0.8, because we had marked the full stop before the sentence too. Listen to each piece, and pull the clip out a little.
- **Cleaning can hurt a voice.** Audacity's noise reduction smooths over six frequency bands, as it's set at first. That took out the noise, but the voice was further from the clean recording than before. With one band, the noise went and the voice stayed.

![The Earth by day. The caption says: Taiwan, and you can see a new hunt](/blog/premiere/invented.webp "The version before, with Kdenlive's own captions. Nobody says this.")
![Kdenlive with the text of the recording. The sentence with a wrong number is marked in blue](/blog/premiere/words.webp "Cutting by words: the marked sentence is about to go.")

## Ten seconds of black

Many cameras record 10-bit colour, which has four times as many steps between dark and light. So we saved the film once more in 10 bits. In Kdenlive's window it looked right. In the saved film, the clip with the new colours was black, for almost ten seconds.

![Three rows of three pictures. In the middle row, the first two are black](/blog/premiere/black-clip.webp "On top Kdenlive's normal film, in the middle its 10-bit film, below the 10-bit film from Shotcut.")

It happened with the presets x264-high10, x265-main10 and ProRes 444, when a clip had the colour wheels and "Enable Track Compositing" was on, as it is at first. It didn't happen with ProRes HQ. Kdenlive warned about losing colour steps, but not about this. Somebody [reported something very similar](https://bugs.kde.org/show_bug.cgi?id=510445) in 2025. Its normal film is fine. So look at the saved film from start to end before you send it to anybody.

And "10 bit" on the label doesn't always mean 10 bits. We saved a soft grey ramp with 128 steps, and counted how many were left.

![Twelve broad bands of grey](/blog/premiere/gradient-kdenlive.webp "Kdenlive, preset ProRes HQ: 32 of 128 steps left.")
![Many fine bands of grey](/blog/premiere/gradient-shotcut.webp "Shotcut in its 10-bit mode, the same preset: all 128.")

Both pictures show a third of the ramp, with five times the contrast, or you wouldn't see it.

- **In Shotcut,** choose Settings, Processing Mode, Native 10-bit CPU, and then a preset from the group ten_bit. Without the mode, ProRes HQ has only 38 steps left, and the file still says 10 bits.
- **In Kdenlive,** the presets ProRes 444 and x264-high10 keep at least 126 of the 128 steps. ProRes HQ and DNxHR-HQ don't, and x265-main10 saves [only 8 bits](https://bugs.kde.org/show_bug.cgi?id=462018).

## The usual work in Premiere, step by step

[steps]

By our count, Kdenlive does four of the ten steps, and part of five more. Take version 26.12 or later: it [closes two security holes](https://kdenlive.org/news/releases/26.12.0/) in opening projects from other people. For the sound of a whole film, go to Ardour.

## What you would miss

- **Your old projects.** The cuts can come along, but don't count on the rest. Finish what you've started in Premiere, and begin the next film in the new program.
- **Speed with large files.** Kdenlive doesn't use the graphics card for everything yet. That is on its plan too.
- **After Effects next door.** Friction and Natron each do a part of what it does.

FilmCraft aims at all of this in one program. Its page says it's [in development](https://getartcraft.com/apps/filmcraft), so it isn't in the steps. Its makers also make Craft Anything, the tool we build with.

## What is in the film

It looks like one night, but it's put together from flights of 2012, 2017 and 2018. The pictures are from the Earth Science and Remote Sensing Unit, NASA Johnson Space Center. The music is the aria from the Open Goldberg Variations, played by Kimiko Ishizaka. The voice is a computer's, made with Kokoro. The captions in the player are ours, not Kdenlive's. The clicks that make the film are [on GitHub](https://github.com/amiriteorg/openclone/tree/main/tried/premiere), with the plan and the measurements. We made the film smaller for this page.
