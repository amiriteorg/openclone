# The film in Kdenlive 26.12.0, as a person does it: with the mouse and the keyboard. The voice is cleaned in Audacity 4.0.2.
. /opt/hand.sh
IN=~/work/in OUT=~/work/out
start() {
  # A person's computer has a sound card. This one is made up, and Kdenlive shows no picture without one.
  pulseaudio --check || pulseaudio --start --exit-idle-time=-1; pactl load-module module-null-sink sink_name=card > /dev/null
  app ~/squashfs-root/AppRun; steady 40; big
  click 701 491; click 681 553; steady 5                     # 24 pictures a second, like the clips
  click 293 945; steady 40; big; steady 10                   # Start Editing
}
first() { # not one of the steps: the first film that the article gives a beginner, exactly as it says. The clip is like one from a phone
  mkdir -p ~/Videos; ffmpeg -v error -y -i "$IN/aurora.mp4" -i "$IN/music.mp3" -t 9 -r 30 -c:v libx264 -crf 18 -c:a aac -ac 2 ~/Videos/IMG_1234.mp4
  pulseaudio --check || pulseaudio --start --exit-idle-time=-1; pactl load-module module-null-sink sink_name=card > /dev/null
  app ~/squashfs-root/AppRun; steady 40; big; click 293 945; steady 40; big; steady 10       # Start Editing
  twice 247 298; sleep 3; click 880 589; say "$HOME/Videos/IMG_1234.mp4"; key Return; sleep 5; shot first-asks; click 362 409; sleep 6  # Switch, to the clip's own format
  drag 150 205 169 690; sleep 3; click 240 566; sleep 1; key shift+r; sleep 2; shot first-cut
  click 275 700; sleep 1; key Delete; sleep 2; click 689 71; sleep 4; click 368 806; sleep 25; shot first-saved; made ~/Videos/untitled.mp4
}
clock() { printf '%02d:%02d:%02d:%02d' $(($1 / 86400)) $(($1 / 1440 % 60)) $(($1 / 24 % 60)) $(($1 % 24)); } # clock 40: picture 40 as Kdenlive writes it
# Search a clip in the Project Bin and look at it in the Clip Monitor. The search loses the keyboard when a clip with sound is chosen or left,
# and more letters would work as shortcuts. So "d" chooses a clip without sound first, and "mu" and "v" are just enough letters.
find_clip() { click 41 443; click 415 116; key ctrl+a; say "$1"; sleep 1.5; click 140 175; sleep 1.5; }
clip_at() { click 868 411; key ctrl+a; say "$(clock "$1")"; key Return; sleep 0.5; }     # go to one picture of the clip
film_at() { click 1383 411; key ctrl+a; say "$(clock "$1")"; key Return; sleep 0.5; }    # and of the film
add() { twice "$1" "$2"; sleep 3; click 880 589; say "$IN/"; key Return; sleep 1.5; say "$3"; key Return; sleep 4; }  # add media to the bin

light() { # Project Settings > Proxy: small copies of all videos wider than 1000 points
  click 20 32; click 90 425; sleep 3; click 613 142; sleep 1; click 756 181; click 523 222; shot light-copies; click 955 795; sleep 1
  local names=""; for n in stars spain sea dawn italy cities storm aurora nile sunrise day; do names+="\"$n.mp4\" "; done
  add 247 298 "$names"
  key ctrl+s; sleep 3; say "$OUT/film.kdenlive"; key Return; steady 240; shot light-ready
  cp "$(grep -B1 'originalurl">.*/day.mp4' "$OUT/film.kdenlive" | grep -o '/[^<]*mkv' | head -1)" "$OUT/light-day.mkv"  # one light copy, to compare later
}
take() { find_clip "$1"; clip_at "$2"; key i; clip_at $(($2 + $3 - 1)); key o; key b; sleep 1; } # take clip from pictures: put this part at the playhead
on_line() { echo $((169 + $1 * 1059 / 2400)); }                                          # where a picture of the film is on the timeline, as it opens
soft() { click "$(on_line "$1")" 715; key u; sleep 1; }                                  # a soft change of one second at the end of the clip at this picture
panels() { click 1537 33; sleep 3; click 1305 33; sleep 3; click 1443 951; sleep 1; }      # after a visit to another page, the panels stay where they are
assemble() {  # "cut" would be the name of a command that hand.sh uses
  take stars 40 192; take spain 20 240; take sea 30 84; take dawn 30 120; take italy 6 84; take cities 150 96; take storm 14 132
  take aurora 24 180; take nile 4 108; take sunrise 8 108; take day 60 144
  soft 100; soft 474; soft 882; soft 1290
  panels
  key ctrl+s; sleep 1; shot assembled
}
notch() { click 380 34; sleep 0.5; at 460 330; at 470 265; sleep 1.5; click 628 423; sleep 2.5; twice 695 490; key ctrl+a; say "$1"; key Tab; twice 695 544; key ctrl+a; say "$2"; key Tab; sleep 0.5; shot "notch-$1"; click 1079 616; steady 20; }
reduce() { click 380 34; sleep 0.5; at 460 330; at 470 297; sleep 1.5; click 641 327; sleep 2; } # Effect > Noise removal and repair > Noise reduction
profile() { drag 868 268 946 268; sleep 0.5; reduce; shot noise-profile; click 641 410; sleep 2; }  # the long pause is nothing but noise
export_voice() { # File > Export audio, on this computer
  key ctrl+shift+e; sleep 3; click 910 678; sleep 3; click 830 367; key ctrl+a; say "$1"; click 830 405; key ctrl+a; say "$OUT"; key Tab; sleep 0.5
  click 1077 747; steady 20; made "$OUT/$1.wav"
}
audacity() { app ~/audacity/squashfs-root/AppRun; steady 30; for i in 1 2 3 4; do click 1001 706; sleep 1; done; click 851 706; sleep 1.5; } # no account, and no number for this computer
soften() { # Effect > EQ and filters > Bass and Treble: 4 dB less treble, so that no "s" is sharp
  key ctrl+a; click 380 34; sleep 0.5; at 460 330; at 470 265; sleep 1.5; click 642 263; sleep 2.5; twice 788 541; key ctrl+a; say -4; key Tab; sleep 0.5; shot treble; click 974 663; steady 20
}
clean() {
  # Three ways were tried. 18 dB with the 6 bands that are preset hurts the voice. Three notch filters for the hum hurt it more. This one doesn't.
  audacity; key ctrl+shift+i; sleep 3; say "$IN/voice.wav"; sleep 1; click 840 550; click 1028 622; sleep 3; steady 20; shot voice-raw  # the first click only closes a list of names
  profile; key ctrl+a; reduce; twice 975 415; key ctrl+a; say 18; key Tab; twice 975 555; key ctrl+a; say 1; key Tab; shot noise-reduction
  click 1023 737; steady 30; shot voice-cleaned; export_voice voice-clean
  soften; export_voice voice-soft
}
saved() { key ctrl+s; sleep 2; }
number() { twice "$1" "$2"; sleep 0.3; key ctrl+a; say "$3"; key Return; sleep 0.7; }     # type into a field of the effect stack
locks() { local y; for y in "$@"; do click 150 "$y"; done; }                             # V2 599, V1 674, A1 749, A2 824
effect() { click 219 443; click 240 150; key ctrl+a; say "$1"; sleep 2; }                 # search in the list of effects
media() { # back to Kdenlive: the music, and the voice that Audacity cleaned
  front Kdenlive; click 41 443
  click 20 116; sleep 3; click 880 589; say "$IN/music.mp3"; key Return; sleep 4
  click 20 116; sleep 3; click 880 589; say "$OUT/voice-soft.wav"; key Return; sleep 4; saved
}
speech() { # Speech Editor: install what it needs, and let Whisper Turbo write down what is said
  find_clip v; click 1205 443; sleep 2; click 1544 406; sleep 4; click 1505 327; sleep 4; shot speech-settings
  click 1218 433; sleep 20; click 960 524; sleep 60; steady 200; click 985 803; sleep 1; click 1544 406; sleep 20; steady 300; shot speech-ready
  click 1566 329; click 1188 370; sleep 1; shot words-before                              # Remove non speech zones
}
say_at() { click 1101 443; sleep 1; film_at "$1"; click 1205 443; sleep 1; drag "$2" "$3" "$4" "$5"; sleep 1; click 1090 370; sleep 1; click 1170 431; sleep 2; }  # put the selected words on the timeline
slips() { # take the two slips out of the text, and put each sentence where it belongs in the film. Another text breaks its lines in other places, so look first
  drag 1213 154 1525 154; sleep 1; shot words-selected; click 1154 370; sleep 2; drag 1466 193 1199 212; sleep 1; click 1154 370; sleep 2; shot words-after
  locks 599 674 824
  say_at 140 1153 136 1204 155; say_at 264 1213 155 1519 174; say_at 534 1528 174 1457 193; say_at 648 1477 193 1283 212
  say_at 840 1293 212 1272 231; say_at 956 1281 231 1306 269; say_at 1190 1315 269 1322 288
  click 1101 443; saved; shot voice-cut; cp "$OUT/film.kdenlive" "$OUT/first-words.kdenlive"
  film_at 690; for i in 1 2 3 4; do key ctrl+plus; done; sleep 2; shot ends-cut-off; for i in 1 2 3 4; do key ctrl+minus; done; film_at 100
}
end_at() { click "$(on_line $(($1 + 30)))" 775; film_at "$2"; key parenright; sleep 1; }  # the piece that begins at one picture ends at another
mend() { # Every piece ended before its last word did. So each is made longer by hand, until the whole word is there
  end_at 140 259; end_at 264 453; end_at 534 638; end_at 648 713; end_at 840 915
  end_at 956 1142; end_at 1190 1280; saved; shot voice-mended
}
music() { # "Overwrite" clears every track that isn't locked, not only the one it writes to
  locks 824 749; click 9 849; film_at 0; find_clip d; find_clip mu; clip_at 0; key i; clip_at 1487; key o; key b; sleep 3; locks 599 674 749; find_clip d; saved; shot music-added
}
duck() { # Auto Duck, the voice above the music, and nothing too loud
  click 130 443; sleep 1; drag 80 320 200 860; sleep 2; click 217 874; sleep 1; film_at 0; key parenleft; sleep 1; film_at 1488; key parenright; sleep 2
  click 700 874; click 1443 951; sleep 1; number 1565 516 -20; number 1565 538 -14; number 1560 560 1000; shot duck
  click 1317 951; sleep 1; number 1308 909 6; number 1393 909 7; shot mixer
  effect limiter; drag 90 420 100 561; sleep 1.5; click 97 561; click 1443 951; number 1561 590 0.8; saved; shot sound
}
fades() { # the last picture and the music end softly
  effect fade; click 800 715; twice 95 308; sleep 2; number 1520 546 "00:00:02:00"; click 700 830; twice 95 376; sleep 2; number 1520 546 "00:00:02:00"; saved; shot fades
}
look_at() { click 672 476; key ctrl+a; say "$(clock "$1")"; key Return; sleep 1; }        # go to a picture of the film, on the Color page
gain() { # gain 72 38 8: so many hundredths more red, green and blue. Typed numbers lose their digits here, the arrow keys don't
  local x; for x in 1318 1360 1399; do
    click $x 552; for ((i = 0; i < $1 / 10; i++)); do key Prior; sleep 0.3; done; for ((i = 0; i < $1 % 10; i++)); do key Up; sleep 0.3; done; shift
  done; sleep 2
}
colour() { # Color page: Lift/gamma/gain, by the scopes and by the next clip
  click 1537 33; sleep 3; click 660 745; look_at 292; click 1130 150; key ctrl+a; say gain; sleep 3; shot colour-before
  twice 1100 196; sleep 3; gain 72 38 8; shot colour-after; saved; click 1305 33; sleep 3
}
subtitles() { click 229 32; sleep 0.7; click 273 513; sleep 1; click 704 "$1"; sleep 3; }  # Sequence > Subtitles
captions() { # only from the voice: with the music, Whisper heard more that nobody said
  click 41 443; film_at 0; key i; film_at 1487; key o; click 90 775; subtitles 726; click 627 509; sleep 0.5; shot captions-window; click 920 653; sleep 15; steady 300; click 830 661; sleep 2; saved; shot captions
  subtitles 692; click 786 659; sleep 0.7; key Down; sleep 0.4; key Return; sleep 0.4; click 786 621; key ctrl+a; say captions.srt; click 1055 622; sleep 2; made "$OUT/captions.srt"
}
title() { # Media > Add media > Add title clip. The captions have a track of their own now, so the others are 60 points lower
  film_at 70; click 162 32; sleep 0.5; click 222 63; sleep 1; click 507 150; sleep 4; big; click 426 974; sleep 1
  twice 1380 261; key ctrl+a; say "URW Gothic"; key Return; sleep 1; twice 1255 297; key ctrl+a; say 92; key Tab  # before the text: afterwards it changes nothing
  click 58 49; click 400 450; sleep 0.5; say "ONE NIGHT ABOVE THE EARTH"; sleep 1; click 30 49; click 450 455; sleep 0.5; click 1266 185; sleep 0.5
  twice 1035 49; key ctrl+a; say 370; key Tab; sleep 0.5; shot title-window; click 1432 974; sleep 2
  film_at 24; find_clip d; find_clip On; drag 770 230 181 690; sleep 2; click 205 690; shot title-placed
  effect fade; twice 90 284; sleep 1; number 1520 546 "00:00:01:00"; twice 95 308; sleep 1; number 1520 642 "00:00:01:00"
  effect transform; film_at 24; twice 103 241; sleep 2; number 1538 802 40; film_at 143; click 1329 770; sleep 1; number 1538 802 -40; shot title-moves
  click 123 599; sleep 0.5; saved                                                          # no captions in the picture itself: they are a file of their own
}
ramp_as() { # ramp_as <height of the preset> <file>: save with one of the presets in "10 Bit"
  click 185 "$1"; sleep 0.7; click 700 73; key ctrl+a; say "$OUT/$2"; sleep 0.3; shot "save-${2%.*}"; click 55 978; sleep 4; steady 300; made "$OUT/$2"; click 52 34; sleep 1
}
film() { # File > Render, MP4 with H.264 and AAC, as it is chosen already
  click 41 443; click 475 116; wheel 200 300 up 30; click 320 775; film_at 292; sleep 1; shot finished; key ctrl+Return; sleep 3; big; click 52 34; sleep 1; click 700 73; key ctrl+a; say "$OUT/film.mp4"
  click 55 978; sleep 5; steady 900; shot film-saved; made "$OUT/film.mp4"; click 52 34; sleep 1
  click 24 157; sleep 0.7; ramp_as 373 film-ten-bit.mp4; click 1551 978; sleep 1; saved    # and once more in "10 Bit", x264-high10
}
ramps() { key ctrl+Return; sleep 3; big; click 52 34; sleep 1; "$@"; click 1551 978; sleep 1; }
with_effect() { # with_effect 196: give the chosen clip the effect at this height in the list, and look if it got it: the stack isn't empty (dark) any more
  local i; for i in 1 2 3; do
    twice 110 "$1"; sleep 3; [ "$(import -window root -crop 1x1+1285+700 -depth 8 gray:- | od -An -tu1)" -gt 45 ] && return; click 185 700; sleep 1
  done; echo "The clip has no effect."; exit 1
}
compositing() { click 24 513; sleep 1; click 140 548; sleep 1; click 185 700; sleep 1; }   # Enable Track Compositing: off, or on again
ten_bit() { # The grey ramp, three times brighter, in the 10-bit presets that people would choose
  panels; click 41 443; add 247 298 ramp.mp4; steady 60; key b; sleep 2; click 185 700; film_at 48
  effect "color l"; with_effect 196; number 1560 568 0.33; number 1560 656 0.33; number 1560 744 0.33; sleep 1; shot ten-bit-levels
  ramps eval 'click 24 157; sleep 0.7; ramp_as 277 ramp-kdenlive-hq.mov; ramp_as 253 ramp-kdenlive-444.mov; ramp_as 205 ramp-kdenlive-dnxhr.mov; ramp_as 373 ramp-kdenlive-x264.mp4; ramp_as 397 ramp-kdenlive-x265.mp4'
  compositing; ramps ramp_as 277 ramp-kdenlive-hq-alone.mov; click 1581 516; sleep 1       # without the tracks above and below. And another effect:
  effect gain; with_effect 196; local x; for x in 1307 1347 1388; do click $x 886; for i in {1..20}; do key Prior; sleep 0.25; done; done; sleep 1; shot ten-bit-gain
  ramps ramp_as 253 ramp-kdenlive-gain-444-alone.mov; compositing; ramps ramp_as 253 ramp-kdenlive-gain-444.mov
}
otio() { # File > OpenTimelineIO Import, into a new project
  click 51 72; sleep 4; click 954 795; sleep 3; click 789 504; sleep 5; click 20 32; sleep 1; click 113 334; sleep 4; say "$IN/cuts.otio"; key Return; sleep 8
  film_at 1420; shot otio; key ctrl+shift+s; sleep 3; key ctrl+a; say "$OUT/otio.kdenlive"; key Return; sleep 3; made "$OUT/otio.kdenlive"
}
