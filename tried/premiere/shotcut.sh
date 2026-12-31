# The grey ramp in Shotcut 26.11.15, as a person does it: with the mouse and the keyboard.
. /opt/hand.sh
IN=~/work/in OUT=~/work/out
start() {
  # A person's computer has a sound card. This one is made up, as for Kdenlive.
  pulseaudio --check || pulseaudio --start --exit-idle-time=-1; pactl load-module module-null-sink sink_name=card > /dev/null
  tar xf /opt/programs/shotcut-*.txz -C ~; app ~/Shotcut.app/shotcut; steady 40; big; steady 10
}
mode() { click 202 28; sleep 1; click 252 85; sleep 1; [ -z "${2:-}" ] || shot "$2"; click 484 "$1"; sleep 4; } # Settings > Processing Mode: 85 native 8-bit, 107 native 10-bit, 129 linear 10-bit
grade() { # grade red green blue: one more Color Grading filter with so much more light. 100 % is twice as much, and there is no more in one
  click 87 699; click 22 301; sleep 2; click 48 187; sleep 1; click 99 247; sleep 3
  local y; for y in 601 630 659; do twice 580 $y; key ctrl+a; say "$1"; shift; key Tab; sleep 0.7; done; sleep 1
}
presets() { click 1050 66; sleep 1; click 222 699; click 150 137; say pro; sleep 1; }     # Export, and only the presets with "pro" in their name. The last five are in "ten_bit"
save_as() { # save_as <height of the preset> <file>
  click 95 "$1"; sleep 1; click 388 677; sleep 3; key ctrl+a; say "$OUT/$2"; sleep 0.3; shot "save-${2%.*}"; key Return; sleep 4; steady 300; made "$OUT/$2"
}
ten_bit() { # The grey ramp, three times brighter, in both kinds of ten bits and as Shotcut is set at first
  click 40 66; sleep 3; say "$IN/ramp.mp4"; key Return; steady 20; mode 107 ten-bit-modes
  click 860 350; key a; sleep 2; click 87 699; drag 527 405 760 405; sleep 1; click 986 595; sleep 1; grade 100 100 100; grade 50 50 50; shot ten-bit-grading
  presets; save_as 520 ramp-shotcut-hq.mov; save_as 506 ramp-shotcut-444.mov; save_as 464 ramp-shotcut-x264.mp4; save_as 478 ramp-shotcut-x265.mp4
  mode 129; save_as 520 ramp-shotcut-linear-hq.mov; mode 85; save_as 520 ramp-shotcut-8-bit-hq.mov
}
frame_at() { click 575 668; key ctrl+a; say "$1"; key Return; click 860 350; sleep 0.7; }   # go to this picture, of the clip or of the film
take() { # take clip from pictures: open it, choose this part, and put it at the end of the film
  click 40 66; sleep 3; say "$IN/$1.mp4"; key Return; sleep 2; steady 20; frame_at "$2"; key i; frame_at $(($2 + $3 - 1)); key o; sleep 0.5; key a; sleep 2
}
soft() { frame_at "$1"; sleep 1; drag "$2" 870 $(($2 - 86)) 870; sleep 2; }              # pull the last clip over the one before it, to this picture. The magnet does the rest
cuts() { # The same film: each clip is a little longer where it goes into the next one
  click 202 28; sleep 1; click 240 275; sleep 1; click 405 341; sleep 1; mode 107          # Settings > Time Format > Frames
  take stars 40 204; take spain 8 252; click 968 751; soft 180 900; take sea 30 96; take dawn 18 132; soft 504 1200
  take italy 6 84; take cities 150 96; take storm 14 144; take aurora 12 192; soft 936 1200; take nile 4 108; take sunrise 8 120; take day 48 156; soft 1332 1200
  click 968 751; sleep 1; click 460 870; sleep 1; click 87 699; frame_at 292; drag 527 405 760 405; sleep 1; grade 72 38 8; shot shotcut  # the blue clip, as in Kdenlive
  key ctrl+s; sleep 3; key ctrl+a; say "$OUT/shotcut.mlt"; key Return; sleep 3; made "$OUT/shotcut.mlt"; grep -q lift_gamma "$OUT/shotcut.mlt" || { echo "The clip has no filter."; exit 1; }
  presets; save_as 464 film-shotcut.mp4
}
