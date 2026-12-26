# The ten Photoshop jobs in PhotoCraft 0.24.6. The points are screen points on a desk of 1600 by 1000, docs/trying.md explains it.

start() { # a fresh start: quit it and start it as if for the first time, because it remembers colours, tools and open panels, and brings unsaved pictures back
  pkill -x photocraft; sleep 2; rm -rf ~/.config/photocraft ~/.local/state/photocraft
  app ~/squashfs-root/AppRun; sleep 6; steady 20
  click 944 580; sleep 1; big; steady 15          # Keep Using CPU, there is no graphics card
}
file() { # its own file window, because this desktop has none. The list has two folders here, so the name is always at the same place
  sleep 1; steady 10
  key ctrl+a; say /home/person/work; key Return; sleep 2; steady 5
  at 700 "${3:-549}"; click 745 "${3:-549}"; sleep 0.5; key ctrl+a; say "$1"; key Return; sleep 2; steady "${2:-60}"
}
along() { # drag through many points: along x y x y ...
  at "$1" "$2"; xdotool mousedown 1; sleep 0.1
  local x=$1 y=$2 i n; shift 2
  while [ $# -gt 1 ]; do
    n=$(( (${1#-} - x) ** 2 + ($2 - y) ** 2 )); n=$(( n > 1600 ? 8 : 3 ))
    for ((i = 1; i <= n; i++)); do xdotool mousemove $((x + ($1 - x) * i / n)) $((y + ($2 - y) * i / n)); sleep 0.02; done
    x=$1; y=$2; shift 2
  done
  sleep 0.1; xdotool mouseup 1; sleep 0.5
}
ctrlclick() { at "$1" "$2"; xdotool keydown ctrl; sleep 0.2; xdotool click 1; sleep 0.2; xdotool keyup ctrl; sleep 1.5; }
modify() { # Select, Modify: 458 Expand, 482 Contract, 506 Feather, and by how much
  click 275 17; sleep 0.6; click 323 410; sleep 0.8; click 530 "$1"; sleep 1.5; key ctrl+a; say "$2"; key Return; sleep 2
}
brush() { # brush 160 50: size and hardness, for the brush in the hand
  click 140 50; sleep 1; twice 372 85; key ctrl+a; say "$1"; key Return; sleep 0.3
  [ -z "$2" ] || { twice 380 141; key ctrl+a; say "$2"; key Return; sleep 0.3; }
  click 140 50; sleep 0.5    # Escape would take the size back
}
open_() { key ctrl+o; file "in/$1" "${2:-60}"; }
png() { click 51 17; sleep 0.5; click 66 410; sleep 0.8; click 315 410; file "out/$1" "${2:-60}"; } # File, Export, Quick Export as PNG
save_as() { key ctrl+shift+s; file "out/$1" "${2:-60}"; }

psd() {
  open_ layer-types.psd                          # a note says that the font isn't there. The text still looks right
  sleep 8; steady 10; shot psd-1
  png layer-types.png
  save_as layer-types-saved.psd
  open_ layer-comps.psd
  at 1100 820; key Return; steady 20             # keep the profile that is in the file
  png layer-comps.png
  click 1360 643; sleep 1                        # open the group "text". The headline in it is a shape, no text any more
  click 1455 725; click 1455 725 3; sleep 1; click 1447 887   # so copy its shadow,
  click 1332 725; key t; key x                   # hide it, take the text tool and white
  click 955 50; sleep 1                          # the panel for letters
  click 220 50; key ctrl+a; say "Open Sans"; sleep 1; click 376 202; sleep 1
  click 370 50; sleep 1; click 386 225; sleep 1  # Semibold
  twice 538 50; key ctrl+a; say 35.5; key Return
  click 1450 672; sleep 1                        # the group, so that the new text goes into it
  click 463 385; sleep 1; say "OPEN CLONE"; key ctrl+a
  wheel 1450 480 up 5; wheel 1450 480 down 1; steady 5
  twice 1518 441; key ctrl+a; say 128; key Return; sleep 1    # as wide as the old headline
  click 1524 50; sleep 1                         # done with the text
  click 1456 714 3; sleep 1; click 1447 911; steady 10        # paste the shadow
  save_as layer-comps-changed.psd
  key v; click 366 17; click 396 362; at 1100 900; steady 10; shot psd-2    # View, 200%
  click 200 82; sleep 1; steady 10               # the other file has real text: change that too
  twice 1368 700; sleep 1; steady 10
  key ctrl+a; say "open clone"; click 1524 50; sleep 1
  save_as layer-types-changed.psd
  key v; at 1200 900; steady 10; shot psd
  made ~/work/out/layer-comps-changed.psd ~/work/out/layer-comps.png ~/work/out/layer-types-changed.psd ~/work/out/layer-types-saved.psd ~/work/out/layer-types.png
}

cut_out() {
  open_ fox.jpg; key ctrl+0; steady 10
  click 20 211; drag 240 220 1006 920; sleep 2; steady 60      # Object Selection: a box around the fox
  at 20 211; xdotool mousedown 1; sleep 1; xdotool mouseup 1; sleep 1; click 148 240; sleep 1; click 349 50  # Quick Selection, taking away
  key bracketright bracketright bracketright bracketright bracketright bracketright bracketright
  local gap                                                   # what is seen between the legs, the snow and a strip beside the tail
  for gap in "481 665 488 822" "585 645 650 642" "585 660 590 850" "625 660 640 850" "665 670 680 850" "700 720 725 870" "740 760 750 880" \
             "646 650 657 870" "466 842 512 847" "575 872 760 908" "785 914 820 915" "1000 850 1001 915"; do
    drag $gap; sleep 1; steady 30
  done
  # Select and Mask shows a fine edge of fur, but in 0.24.6 its OK changes nothing. So the edge comes from the colours: red minus blue
  click 275 17; sleep 1; click 350 590; sleep 2; say fox; click 948 546; sleep 2; key ctrl+d   # keep the selection as a channel
  click 131 17; sleep 1; click 160 395; sleep 2               # Image, Calculations: blue taken away from red
  click 760 528; sleep 1; wheel 760 800 down 10; click 720 895; sleep 1; click 760 416; sleep 1; click 709 519; sleep 1
  click 995 416; sleep 2; steady 10
  click 1410 517; sleep 1; click 1410 714; sleep 2            # the new channel
  key ctrl+l; sleep 2; steady 10; twice 831 539; key ctrl+a; say 40; key Tab; sleep 1; click 948 661; sleep 3; steady 10
  ctrlclick 1363 683; modify 482 34; modify 506 8; key alt+BackSpace; sleep 2; key ctrl+d      # all white well inside the fox
  ctrlclick 1363 683; modify 482 4; modify 506 3              # legs and ears are black like nothing else in red and blue, paint them white
  key b; brush 160 0
  along 405 690 430 790 450 790 455 690; along 510 680 530 825 550 825 545 700
  along 700 700 720 740 775 790 785 890; along 440 250 400 285 450 330; along 270 250 262 340
  key ctrl+d; ctrlclick 1363 683; key ctrl+shift+i; sleep 1; modify 506 2
  key x; brush 160 100; along 690 880 760 895 832 918; key ctrl+d                              # the snow under the feet black
  brush 14 50; along 830 795 829 830 825 865 820 897; along 827 850 817 898                    # and the gap between the hind legs
  steady 10; shot cut-out-channel
  ctrlclick 1363 715; key ctrl+2; sleep 1; click 1340 517; sleep 1    # the channel becomes the mask of the layer
  twice 1424 638; sleep 2; key Return; sleep 1; click 1467 974; sleep 2; steady 10
  png cut-out.png; save_as cut-out.pcraft
  at 1100 940; key v; steady 10; shot cut-out
  made ~/work/out/cut-out.pcraft ~/work/out/cut-out.png
}

number() { twice "$1" 50; key ctrl+a; say "$2"; key Tab; sleep 0.7; } # a number in the bar at the top, by the place of its field
strokes() { # give the pen its lines and wait until it has drawn them all
  local all; all=$(cat; echo .); all=${all%.}
  printf '%s' "$all" | pen
  sleep "$(printf '%s' "$all" | awk 'NF { points++ } !NF { lifts++ } END { print points * 0.0095 + lifts * 0.12 + 1 }')"
}
grass() { # blades of grass with the pen along a line, thick below and thin above: grass 112 834 206 832 13
  awk -v x0="$1" -v y0="$2" -v x1="$3" -v y1="$4" -v h="$5" 'BEGIN { srand(7 + x0)
    for (x = x0; x <= x1; x += 1.6) {
      y = y0 + (y1 - y0) * (x - x0) / (x1 - x0); t = h * (0.35 + rand() * 0.75); s = (rand() - 0.4) * 5
      for (i = 0; i <= 8; i++) printf "%.2f %.2f %.3f\n", x + s * i * i / 64, y + 2 - t * i / 8, 0.75 * (1 - i / 8) + 0.06; print "" } }' | strokes
}

combine() { # needs cut-out.pcraft from the job before
  open_ plain.jpg; key ctrl+o; file out/cut-out.pcraft
  click 181 17; sleep 1; click 220 115; sleep 1.5              # Layer, Duplicate Layer, into the other picture
  key ctrl+a; say Fox; click 770 511; sleep 1; click 732 541; sleep 1; click 948 575; sleep 2; steady 15
  click 128 82; sleep 1; key ctrl+0; steady 10
  click 88 17; sleep 1; click 133 601; sleep 1.5; click 410 577; sleep 2; steady 15            # Edit, Transform, Flip Horizontal
  key ctrl+t; sleep 1.5; steady 10
  number 462 50; number 718 6; number 207 1046; number 332 2560; click 767 113; sleep 2; steady 20   # half as big, turned a little, at the left
  click 1450 669; sleep 1; key ctrl+shift+n; sleep 2; key ctrl+a; say Shadow                   # a layer under the fox, set to Multiply
  click 755 511; sleep 1.5; click 713 622; sleep 0.5; click 951 574; sleep 1.5
  ctrlclick 1416 638; key alt+BackSpace; sleep 1; key ctrl+d   # the shape of the fox in black,
  key ctrl+t; sleep 1.5; steady 10; click 529 50               # laid on the ground to the right, where the shadows of the ponies fall
  number 598 25; number 814 60; number 207 1404; number 332 3075; number 735 -5; click 1474 50; sleep 2; steady 10
  click 323 17; sleep 1; click 327 266; sleep 1.5; click 610 362; sleep 2; steady 10           # Filter, Blur, Gaussian Blur
  key ctrl+a; say 22; key Tab; sleep 1; steady 15; key Return; sleep 2; steady 10
  twice 1540 579; key ctrl+a; say 62; key Return; sleep 1
  click 1416 638; sleep 1; key d; key x; key b; sleep 1        # on the mask of the fox, with a brush that follows the pressure:
  click 140 50; sleep 1; click 342 366; sleep 0.5; click 140 50; sleep 0.5; brush 16
  grass 108 835 206 832 13; grass 294 812 322 810 10; grass 340 804 366 803 9; sleep 2; steady 20    # blades of grass in front of its feet
  png combine.png; save_as combine.pcraft
  key v; at 1100 940; steady 10; shot combine
  made ~/work/out/combine.pcraft ~/work/out/combine.png
}

source_at() { # where the Clone Stamp copies from. The desktop keeps Alt and a click for itself, so Alt is held in a small window of the program
  front "Modifier Keys"; click 549 207; click "$1" "$2"; sleep 0.5
  front "Modifier Keys"; click 549 207; front "PhotoCraft"; sleep 0.5
}

remove() {
  open_ snow-fox.jpg; key ctrl+0; steady 10
  at 20 334; xdotool mousedown 1; sleep 1; xdotool mouseup 1; sleep 1; click 124 362; sleep 1; brush 190    # the Remove Tool, once over the whole fox
  along 368 652 385 630 400 610 415 585 435 562 470 558 505 555 525 538 540 540 560 540 556 565 545 585 520 575 480 580 440 585 420 605 \
    405 640 380 650 420 640 440 615 480 600 520 600 535 615 530 638 500 625 460 625 450 650 420 645
  sleep 3; steady 200; shot remove-1
  # it leaves a bump in the edge of the snow and the same twigs twice: copy over them with the Clone Stamp, at 50%
  click 366 17; click 396 338; sleep 1; key h; drag 400 800 1000 420; sleep 1
  key ctrl+minus; sleep 1; key ctrl+minus; sleep 1; steady 5; drag 500 700 830 700; sleep 1; key s; sleep 0.5; steady 10
  click 419 17; sleep 1; click 460 556; sleep 2                # Window, Modifier Keys. It opens behind the big window
  source_at 245 533; brush 130 30; along 705 537 780 533 860 533 960 538 1050 543; sleep 1; steady 20
  source_at 560 432; brush 150 30; along 775 405 815 402 850 402; sleep 1; steady 20
  png remove.png
  at 1100 940; steady 10; shot remove-close; key ctrl+0; sleep 1; steady 10; shot remove
  made ~/work/out/remove.png
}

light() {
  open_ three-horses.jpg; key ctrl+0; steady 10
  click 1439 291; sleep 1; click 1382 324; sleep 1.5           # Adjustments: Curves,
  click 1439 291; sleep 1; click 1538 324; sleep 1.5; steady 10    # and Photo Filter with a warm colour
  drag 1455 502 1455 712; sleep 1                              # more room for the curve
  twice 1555 350; key ctrl+a; say 35; key Tab; sleep 1; steady 10
  click 1368 879; sleep 1; steady 10; drag 1399 552 1398 526; sleep 1; steady 20    # lift the curve
  png light-1.png; at 1100 940; steady 5; shot light-1
  save_as light.pcraft
  key ctrl+w; sleep 2; steady 10; shot light-closed            # close it
  key ctrl+o; file out/light.pcraft; key ctrl+0; steady 15
  click 1368 879; sleep 1; steady 10; shot light-again         # the curve is still there
  drag 1398 526 1396 499; sleep 1; steady 20                   # a good deal brighter
  click 1368 848; sleep 1; twice 1555 350; key ctrl+a; say 70; key Tab; sleep 1; steady 20    # and warmer
  png light-2.png; at 1100 940; click 1368 879; sleep 1; steady 10; shot light
  click 1332 848; sleep 0.5; click 1332 879; sleep 1; steady 20    # both eyes off
  png light-hidden.png; shot light-hidden
  made ~/work/out/light-1.png ~/work/out/light-2.png ~/work/out/light-hidden.png ~/work/out/light.pcraft
}

raw() {
  rm -f ~/work/in/*.xmp                                        # it writes its settings next to the raw file and would find them again
  open_ canon-5d-mark-4.cr2 90; sleep 1; front "RAW Develop"; big; sleep 1; steady 20
  twice 1555 316; key ctrl+a; say 0.35; key Tab; sleep 1; steady 20    # Exposure
  click 1115 654; sleep 1; steady 5                                    # Color. There is no dropper for grey, only two sliders
  twice 1555 685; key ctrl+a; say -3; key Tab; sleep 1; steady 20      # Temperature, a little cooler
  at 540 930; sleep 1; shot raw
  click 1550 980; sleep 3; steady 90; shot raw-open
  save_as raw-canon-5d-mark-4.png; key ctrl+w; sleep 2; steady 10
  local name
  for name in canon-r6-mark-2.cr3 nikon-z6-2.nef sony-a7-3.arw fuji-x-t4.raf; do    # the others as they come
    open_ $name 90; sleep 2; steady 60; shot "raw-${name%.*}"
    front "RAW Develop" || { key Escape; continue; }
    big; sleep 1; click 1550 980; sleep 3; steady 90; shot "raw-${name%.*}-open"
    save_as "raw-${name%.*}.png"; key ctrl+w; sleep 2; steady 10
  done
  made ~/work/out/raw-{canon-5d-mark-4,canon-r6-mark-2,nikon-z6-2,sony-a7-3,fuji-x-t4}.png
}

flyout() { at 20 "$1"; xdotool mousedown 1; sleep 1; xdotool mouseup 1; sleep 1; click 140 "$2"; sleep 1; } # hold a tool, and pick another from behind it
colour() { twice 1358 256; key ctrl+a; say "$1"; key Return; sleep 0.5; }
layer() { key ctrl+shift+n; sleep 1.5; key ctrl+a; say "$1"; click 951 574; sleep 1; }
hit=270
preset() { # preset "Oil Bristle" 190: a brush from the list and its size. The list sits lower once brushes were used, and lower still under one with a hardness
  click 140 50; sleep 1; key ctrl+a; say "$1"; sleep 1; click 300 $hit; sleep 1
  case $1 in *Round*) hit=352; twice 372 85 ;; *) hit=328; twice 372 100 ;; esac
  key ctrl+a; say "$2"; key Return; sleep 0.3; click 140 50; sleep 0.5
}
wave() { # wave y height length shift [press]: one long stroke from side to side, every second time from the right
  way=$((1 - ${way:-0}))
  awk -v y="$1" -v h="$2" -v l="$3" -v s="$4" -v p="${5:-1}" -v w=$way 'BEGIN { for (i = 0; i <= 100; i++) { x = 44 + 12.06 * (w ? i : 100 - i)
    printf "%.1f %.1f %.3f\n", x, y + h * sin((x + s) / l) + h * 0.45 * sin((x + s) / l * 2.3 + 1), p }; print "" }'
}
hill() { # hill top height length shift bottom step [press]: such strokes one below the other
  local y; for ((y = $1; y < $5; y += $6)); do wave $y $2 $3 $4 ${7:-0.9}; done | strokes; steady 60
}
dab() { printf '%s\n' "$1 $2 1" "$1.3 $2 1" "" | strokes; steady 20; }
blades() { # blades low high short tall lean many: tall grass, thick below and thin above
  awk -v a="$1" -v b="$2" -v s="$3" -v t="$4" -v l="$5" -v n="$6" 'BEGIN { srand(n + t)
    for (j = 0; j < n; j++) { x = 50 + 1195 * (j + rand()) / n; y = a + (b - a) * rand(); h = s + (t - s) * rand() ^ 1.5; d = h * (l + (rand() - 0.5) * 0.9); m = int(h / 9) + 5
      for (i = 0; i <= m; i++) { u = i / m; printf "%.1f %.1f %.3f\n", x + d * u * u, y - h * u, 0.9 * (1 - u) * (u < 0.2 ? 0.2 + 4 * u : 1) + 0.03 } print "" } }' | strokes
}

paint() {
  key ctrl+n; sleep 2; steady 5; twice 974 342; key ctrl+a; say 2000; key Tab; twice 974 391; key ctrl+a; say 1250; key Tab; sleep 1; click 1171 733
  sleep 2; steady 15; key ctrl+0; steady 10; key d; key b; sleep 1
  number 860 0                                                 # Smoothing off: at the usual 10% every line ends too early
  preset "Hard Round Pressure Size" 120
  awk 'BEGIN { for (i = 0; i <= 240; i++) printf "%.2f 520 %.4f\n", 130 + 1030 * i / 240, 0.05 + 0.95 * i / 240 }' | strokes; steady 10
  png paint-pressure.png; key ctrl+z; sleep 1; steady 10

  local y; way=0
  layer Sky; preset "Soft Round Large" 300                     # two colours,
  colour 4a62a8; for y in 160 225 290 350; do wave $y 12 260 40; done | strokes; steady 20
  colour ffb08a; for y in 460 520 580 640 700 760 820 880; do wave $y 14 240 300; done | strokes; steady 20
  flyout 363 439; preset "Oil Bristle" 190                     # and the Mixer Brush, without colour of its own, to pull them into each other
  click 267 50; number 912 80; number 1032 20; number 1142 90
  for y in 330 470 385 440 300 410 500 355 250 540; do wave $y 34 $((130 + y / 5)) $((y * 7)) 0.8; done | strokes; steady 90
  flyout 363 367; layer Sun; preset "Soft Round Large" 620; colour fff0c0   # a wide glow, a smaller one, and the sun
  number 517 30; dab 850 520; brush 340; number 517 45; dab 850 520
  brush 118 70; colour fffbe6; number 517 100; dab 850 520

  layer Hills; way=0                                           # three hills, each first in one colour and then with charcoal or chalk over it
  preset "Hard Round" 100; colour 9f7a92; hill 606 16 95 30 700 40 1
  preset Charcoal 100; colour b98a98; hill 590 16 95 30 600 30; colour 8d6a88; hill 640 16 95 30 660 30
  preset "Hard Round" 100; colour 6b6286; hill 668 20 120 400 780 40 1
  preset Charcoal 100; colour 8776a0; hill 652 20 120 400 670 30; colour 5b5478; hill 706 20 120 400 720 30
  preset "Hard Round" 100; colour 33505a; hill 742 16 170 700 920 36 1
  preset Charcoal 100; colour 4f7a6c; hill 726 16 170 700 800 34; preset Chalk 120; colour 284746; hill 800 12 170 700 920 30 0.7

  layer Grass; preset "Hard Round Pressure Size" 14
  colour 46705f; blades 815 850 18 40 0.15 170; colour 2a4c44; blades 860 890 40 80 0.2 170
  colour 8a8f5a; blades 880 900 50 110 0.25 40
  brush 20; colour 152c2b; blades 899 905 70 190 0.25 180; brush 9; colour d9ac70; blades 899 905 80 170 0.3 20; steady 20
  png paint.png; save_as paint.pcraft
  at 1100 940; steady 10; shot paint
  click 140 50; sleep 1; key ctrl+a BackSpace; sleep 1; wheel 342 700 down 4; sleep 1; shot paint-brushes; click 140 50
  made ~/work/out/paint-pressure.png ~/work/out/paint.pcraft ~/work/out/paint.png
}

value() { twice "$1" "$2"; key ctrl+a; say "$3"; key Tab; sleep 0.5; } # a number in a window, by the place of its field

text() {
  open_ plain.jpg; key ctrl+0; steady 10; key t; key x; sleep 1
  click 370 50; sleep 1; click 386 128; sleep 0.5; value 466 50 150    # SemiBold, 150 points
  click 112 310; sleep 1; say "Open skies"; sleep 1; click 1524 50; sleep 1
  click 1440 974; sleep 1; click 1435 742; sleep 2             # fx, Stroke: 16 points wide, around the outside, dark blue
  value 932 235 16; click 746 375; sleep 1.5; key ctrl+a; say 17375e; key Tab; sleep 0.5; click 995 357; sleep 1
  click 828 263; sleep 1; click 793 294; sleep 1
  click 584 503; sleep 1.5; value 932 291 55; value 932 393 50; value 932 449 45; steady 10; shot text-effects    # and Drop Shadow
  click 1038 215; sleep 1.5; steady 10
  click 1422 729; sleep 1                                      # the photo, or the next lines would change the headline
  click 370 50; sleep 1; click 386 80; sleep 0.5; value 466 50 30; colour 17375e
  drag 118 362 522 480; sleep 1; say "A free, open source alternative to every paid tool people rely on. Software comes first."; sleep 1; steady 5
  shot text-box; click 1524 50; sleep 1; steady 10
  png text-1.png; key v; at 1100 940; steady 10; shot text-1
  save_as text.pcraft; key ctrl+w; sleep 2; steady 10; shot text-closed
  key ctrl+o; file out/text.pcraft; key ctrl+0; steady 10
  twice 1368 638; sleep 1; steady 10; key ctrl+a; say "Wide open skies"; sleep 1; click 1524 50; sleep 1; steady 10    # only the words
  png text-2.png; save_as text-changed.pcraft; key v; at 1100 940; steady 10; shot text
  made ~/work/out/text-1.png ~/work/out/text-2.png ~/work/out/text-changed.pcraft ~/work/out/text.pcraft
}

web() {
  open_ crooked.jpg; key ctrl+0; steady 10; key c; sleep 1
  value 327 50 3; value 439 50 2                               # cut to 3 by 2
  click 624 50; sleep 1; at 54 845; xdotool mousedown 1; sleep 0.3    # Straighten: pull a line along the horizon, from the sea at the left edge to the shore at the right one
  local x; for x in 100 400 800 1100 1200 1239; do xdotool mousemove $x $((845 - (x - 54) * 66 / 1185)); sleep 0.15; done; sleep 0.5; shot web-line
  xdotool mouseup 1; sleep 2; steady 10; shot web-crop; click 1524 50; sleep 2; steady 15
  click 51 17; sleep 0.5; click 66 410; sleep 1; click 290 434; sleep 3; steady 20    # File, Export, Export As
  click 628 274; sleep 1; key j Return; sleep 2; steady 10
  value 560 504 1600; value 850 302 78; sleep 2; steady 10; at 1100 640; shot web-size    # it shows the size of the file
  click 1087 756; file out/web.jpg
  click 1574 905; key v; key ctrl+0; at 1100 960; steady 10; shot web    # a note warns of "lossy compression", close it
  made ~/work/out/web.jpg
}

print_() {
  open_ fox.jpg; key ctrl+0; steady 10
  click 88 17; sleep 1; click 150 829; sleep 2; click 895 765; file in/print-shop.icc 20 563; sleep 1; shot print-profile    # Edit, Color Settings, Load the profile
  click 1075 769; sleep 2; steady 10; click 1290 174; sleep 1    # the panel Info counts the inks under the pointer
  at 420 320; sleep 1; shot print-before
  click 131 17; sleep 1; click 160 46; sleep 1.5; click 385 167; sleep 3; steady 20    # Image, Mode, CMYK Color
  save_as print.tif 10; click 618 481; click 948 573; sleep 3; steady 60    # with LZW it gets smaller
  click 1410 517; sleep 1; at 420 320; sleep 1; steady 10; shot print    # the four inks among the channels
  made ~/work/out/print.tif
}
