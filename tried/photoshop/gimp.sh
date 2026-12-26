# The ten jobs in GIMP 3.2.8, done with mouse, keyboard and pen. Run one after ". /opt/gimp.sh", for example "psd".
# Points are places on the screen, 1600 by 1000. Every job starts a new GIMP with its own first settings.
IN=/home/person/work/in OUT=/home/person/work/out

# --- What the jobs have in common ---
# An older result is removed before saving, so that GIMP needn't ask whether to replace it.

start() { # a GIMP that has never been used, with more room for the panels
  pkill -f org.gimp.GIMP; sleep 2; rm -rf ~/.config/GIMP ~/.cache/gimp ~/.local/share/gimp ~/.local/share/recently-used.xbel
  app ~/squashfs-root/AppRun; till "GNU Image" 120; steady 60
  click 670 673; steady 10                      # close the welcome window
  front "GNU Image"; big; steady 10
  drag 191 522 262 522                          # tool options wider
  drag 1342 522 1240 522                        # layers wider
  drag 1420 609 1420 330; steady 5              # layers higher, brushes lower
}
till() { # wait for a window. Without it the steps make no sense, so stop
  local i; for i in $(seq "${2:-30}"); do windows | grep -q "$1" && { sleep 0.5; steady 20; return; }; sleep 1; done
  echo "The window \"$1\" didn't open."; exit 1
}
gone() { # wait until it is closed
  local i; for i in $(seq "${2:-60}"); do windows | grep -q "$1" || { sleep 0.5; steady 20; return; }; sleep 1; done
  echo "The window \"$1\" didn't close."; exit 1
}
work() { local p; for p in $(pgrep -f 'squashfs-root|darktable'); do cut -d' ' -f14 "/proc/$p/stat" 2>/dev/null; done | awk '{ s += $1 } END { print s + 0 }'; }
idle() { # wait until GIMP and its helpers have stopped working, for at most so many seconds
  local a b end=$((SECONDS + ${1:-180})); sleep 1
  while [ $SECONDS -lt $end ]; do a=$(work); sleep 1.5; b=$(work); [ $((b - a)) -gt 60 ] || break; done; steady "${2:-20}"
}
cmd() { # GIMP's own search for commands. cmd "words" 2 takes the third thing it finds
  key slash; till "Search Actions"; say "$1"; sleep 1.5; local i; for ((i = 0; i < ${2:-0}; i++)); do key Down; done; key Return; sleep 1; steady 10
}
fit() { key shift+ctrl+j; steady 20; }          # fit the picture into the window
put() { twice "$1" "$2"; key ctrl+a; say "$3"; key Tab; } # put 890 504 2: write a value into a field
pick() { # open a file, and keep its colour profile when GIMP asks
  key ctrl+o; till "Open Image"; key ctrl+l ctrl+a; say "${2:-$IN}/$1"; sleep 0.5; key Return
  local i; for i in $(seq 60); do
    windows | grep -q "Import PSD" && return
    windows | grep -q "Embedded Working Space" && key Return
    windows | grep -q -e "Open Image" -e "Embedded" || { sleep 1; steady 30; return; }
    sleep 1
  done; echo "$1 didn't open."; exit 1
}
export_() { rm -f "$OUT/$1"; key shift+ctrl+e; till "Export Image"; key ctrl+a; say "$OUT/$1"; sleep 0.5; key Return; till "Export Image as"; } # Export As, up to the settings
export_now() { key Return; gone "Export Image"; idle; }
save() { rm -f "$OUT/$1"; key shift+ctrl+s; till "Save Image"; key ctrl+a; say "$OUT/$1"; sleep 0.5; key Return; gone "Save Image"; idle; }  # Save As, GIMP's own format
view() { LEFT=$1 TOP=$2 ZOOM=$3; }              # where the picture is on the screen, and how many screen points one picture point has
on() { echo "$@" | awk -v l=$LEFT -v t=$TOP -v z=$ZOOM '{ for (i = 1; i < NF; i += 2) printf "%d %d ", l + $i * z + 0.5, t + $(i + 1) * z + 0.5 }'; } # on x y …: points of the picture as points on the screen
clicks() { while [ $# -gt 1 ]; do click "$1" "$2"; shift 2; done; }  # clicks x y x y …: one point after the other
trace() { # trace x y x y …: one line with the button held down
  local x=$1 y=$2 i; at "$x" "$y"; xdotool mousedown 1; sleep 0.15; shift 2
  while [ $# -gt 1 ]; do
    for i in 1 2 3 4 5 6 7 8; do xdotool mousemove $((x + ($1 - x) * i / 8)) $((y + ($2 - y) * i / 8)); sleep 0.02; done
    x=$1 y=$2; shift 2
  done; sleep 0.15; xdotool mouseup 1; sleep 0.4
}
draw() { # like pen, but wait until the last stroke is on the paper
  local t; t=$(cat); echo "$t" | pen; sleep "$(echo "$t" | awk '{ s += NF ? 0.0092 : 0.11 } END { print s }')"; idle 60 10
}
blades() { # blades x1 x2 y number height: blades of grass with the pen, pressed at the root and lighter towards the tip
  awk -v a="$1" -v b="$2" -v y="$3" -v n="$4" -v h="$5" 'BEGIN { srand(a + b + y)
    for (i = 0; i < n; i++) { x = a + (b - a) * rand(); r = y + (rand() - 0.3) * h * 0.4; t = h * (0.5 + 0.5 * rand()); s = (rand() - 0.5) * h * 0.7
      for (k = 0; k <= 12; k++) { q = k / 12; printf "%.1f %.1f %.3f\n", x + s * q * q, r - t * q, (1 - q) * 0.9 + 0.05 } print "" } }' | draw
}

# --- 1. A Photoshop file ---

psd() {
  start
  pick layer-types.psd
  till "Import PSD"; twice 800 328; steady 5; shot psd-notice # what GIMP says it can't take over, on the whole screen
  key Return; till "Embedded Working Space"     # OK
  key Return; gone "Open Image"                 # keep the picture's colour profile
  fit
  export_ layer-types.png; click 511 470; export_now  # with "Save color profile"
  export_ layer-types-saved.psd; export_now
  click 1435 538; click 1322 538; sleep 2       # the effects that came along: "effects layer", fx
  shot psd; key Escape

  pick layer-comps.psd
  till "Import PSD"; key Return; till "Embedded Working Space"; key Return; gone "Open Image"  # OK, keep the profile
  fit
  export_ layer-comps.png; click 511 470; export_now
  click 1347 484; steady 5                      # open the group "text"
  click 1452 560; click 1262 560; steady 5      # the headline is only points now: choose it and hide it
  click 239 125                                 # text tool
  twice 150 316; key ctrl+a; say "Open Sans Semi"; sleep 1.5; click 158 341  # a font that looks close
  put 65 345 49
  click 130 474; sleep 2; twice 975 618; key ctrl+a; say ffffff; key Tab; click 1063 716 # white
  put 75 618 7                                  # space between letters
  click 388 146; sleep 1; say "OPEN CLONE"; steady 5
  key Escape Escape; click 1452 560
  cmd "drop shadow"
  put 890 504 2; put 890 532 2; put 920 560 2; put 920 672 0.8; click 935 788; steady 10
  export_ layer-comps-changed.psd; export_now
  shot psd-changed
  made ~/work/out/layer-comps-changed.psd ~/work/out/layer-comps.png ~/work/out/layer-types-saved.psd ~/work/out/layer-types.png
}

# --- 2. Cut out the fox ---

cut_out() {
  start
  pick fox.jpg; fit; view 285 212 0.18955
  cmd "foreground select"
  # a rough line around the fox, a little outside its fur, then Enter
  clicks $(on 873 378 1027 411 1148 543 1330 543 1522 400 1699 356 1754 455 1715 675 1710 852 1963 896 2513 951 3009 973 3284 1117 3559 1414 3736 1723 3824 2109 3890 2550 3934 2991 3967 3300 3372 3300 3350 3272 3207 3256 3174 3206 2921 3206 2910 3102 2943 2881 2910 2749 2811 2638 2668 2506 2557 2357 2469 2197 2403 2142 2183 2153 2139 2120 2166 2330 2178 2936 1908 2947 1864 2660 1809 2330 1765 2153 1743 2175 1754 2440 1743 2853 1500 2809 1440 2550 1374 2219 1319 2076 1109 1955 961 1723 796 1503 752 1227 763 1061 785 896 785 620)
  key Return; sleep 2
  # paint over what is surely fox, close to the edge with a thin line, then the inside with thick ones
  put 180 443 80
  trace $(on 928 554 939 703 939 841); trace $(on 1010 620 1082 731 1330 720 1495 675 1588 576 1621 510)
  trace $(on 1599 620 1599 896 1743 1028 2183 1083 2513 1117 3009 1128 3229 1254 3438 1514 3581 1789 3670 2109 3747 2440 3802 2936 3813 3272)
  trace $(on 895 924 895 1172 939 1365 1027 1530 1137 1751 1330 1889 1467 1999 1687 2043)
  trace $(on 1577 2164 1588 2423 1610 2616 1599 2716)
  trace $(on 1880 2109 1941 2164 1979 2423 2001 2683 2012 2826); trace $(on 1963 2026 2183 1999 2513 1988 2679 2109 2756 2247 2948 2528 3064 2732 3086 2958 3064 3124)
  trace $(on 3229 2550 3279 2705 3312 2887 3284 3179); trace $(on 3422 2660 3422 2991 3383 3245 3477 3272 3813 3272)
  put 180 443 300; trace $(on 1192 924 1302 1227 1412 1668 1632 1778 1853 1337 2513 1392 3064 1392 3284 1668 3449 2109 3559 2550 3614 3157); trace $(on 1908 1778 2513 1723 3009 1778 3119 2219 3174 2440)
  put 180 443 180; trace $(on 1109 813 1302 841 1522 868 1566 1006 1577 1227 1533 1447 1743 1227 2073 1172 2734 1227 3174 1392 3449 1778 3614 2219 3703 2660 3725 3184)
  trace $(on 1908 1602 2458 1602 3009 1602); trace $(on 1963 1933 2513 1933 2789 1999 2954 2219); trace $(on 1054 841 1027 1227 1192 1668 1522 1916 1798 1955 1908 1999)
  click 30 393; put 180 443 14; trace $(on 3218 2881 3196 3002 3174 3129); click 30 371  # the gap between the back legs is background
  sleep 2; click 1100 186; idle 180 2           # Select. GIMP works out the fur
  key ctrl+t                                    # hide the moving dashes
  click 1530 985; till "Add Layer Mask"; click 674 518; click 912 681; sleep 2 # turn the selection into a mask
  key shift+ctrl+a; idle
  click 1374 479; cmd "hue-saturation"; till "Hue-Saturation"  # take the blue of the old background out of the fur
  click 794 643; put 915 778 -100; click 849 620; put 915 778 -100; click 935 925; idle
  export_ cut-out.png; export_now
  save cut-out.xcf
  click 1410 479; sleep 1; shot cut-out         # the mask is chosen, so it can be painted on
  made ~/work/out/cut-out.png ~/work/out/cut-out.xcf
}

# --- 3. The fox in another landscape ---

combine() {
  start
  pick plain.jpg; fit; view 284 211 0.1663
  key ctrl+alt+o; till "Open Image as Layers"; key ctrl+l ctrl+a; say "$OUT/cut-out.xcf"; key Return; gone "Open Image"; idle # with its mask
  cmd "scale layer"; till "Scale Layer"; put 760 464 2600; click 938 655; idle # smaller
  cmd "flip horizontally" 2; idle               # turned the other way. The first two hits turn the whole picture or only the view
  key m; drag 766 510 532 652; idle             # moved to the lower left
  # the shadow: GIMP's own filter makes it, on a layer of its own
  cmd "masks to selection"; key ctrl+t; idle
  cmd "perspective"; till "^Perspective"
  put 890 332 30; put 818 369 20; put 818 406 0.9; put 895 443 60; put 895 517 60; click 617 585; click 938 670; gone "^Perspective"; idle
  key shift+ctrl+a; click 1460 479; cmd "lower layer"; idle # under the fox
  click 1500 382; sleep 1.5; click 1284 763; idle          # layer mode Multiply
  # closer to the feet: they were hidden behind a rock in the old picture, so let them stand in the grass
  key z; drag 385 715 620 815; idle
  click 1410 479; key p; sleep 1                           # paint black on the fox's mask with the pen
  echo "700 820 0.5" | draw                                # GIMP keeps a brush size for the pen alone, so touch an empty place first
  put 150 407 51; awk 'BEGIN { for (x = 300; x <= 505; x += 5) print x, 696, 1 }' | draw # the straight end of the tail
  put 150 407 6                                            # and blades of grass
  blades 322 500 702 95 62; blades 500 560 690 40 52; blades 555 625 670 40 52; blades 940 1004 567 40 52; blades 1080 1155 527 40 52
  click 1460 506; put 150 407 110; put 180 330 80          # a big soft brush on the shadow's layer, darker close to the feet
  trace 335 704 520 697; trace 540 678 660 656; trace 935 566 1045 556; trace 1075 527 1185 517; idle
  fit; key m; click 1460 506; sleep 1
  export_ combine.png; export_now
  save combine.xcf
  shot combine
  made ~/work/out/combine.png ~/work/out/combine.xcf
}

# --- 4. Take the fox out of the snow ---

from() { at "$1" "$2"; xdotool keydown ctrl; click "$1" "$2"; xdotool keyup ctrl; sleep 0.5; } # from x y: where the clone tool copies from

remove() { # GIMP comes with a clone and a healing tool, not with one that removes things by itself. So this is done by hand
  start
  pick snow-fox.jpg; fit
  key shift+ctrl+n; till "New Layer"; key Return; idle     # paint on an empty layer, the photo stays as it is
  key z; drag 378 470 827 712; idle                        # closer
  key c; sleep 1.5; click 30 385; click 200 430; sleep 1.5; click 38 461; put 150 507 280 # clone tool: Sample merged, Aligned, a big soft brush
  from 444 520                                             # the left half, with what is to the left of the fox at the same height
  trace 650 520 600 540 575 560 560 590 565 610; trace 650 455 735 455; trace 610 500 740 500; trace 590 550 740 550; trace 575 600 700 600; idle
  from 1000 520                                            # the right half, with what is to the right
  trace 806 520 900 500; trace 830 415 915 415; trace 750 455 905 455; trace 745 500 880 500; trace 745 550 865 550; trace 740 600 860 600; idle
  put 150 507 170; from 1115 520                           # leaves and twigs that are there twice now: cover them with others
  trace 745 520 760 530 772 547; trace 815 421 901 421; trace 827 481 850 470; idle
  from 477 501; trace 590 501 600 506 612 512; idle
  fit; key z; drag 528 470 977 712; idle                   # the same a little further to the right
  key c; sleep 1; from 1050 535; trace 434 535 460 537 478 540; trace 438 508 442 485; idle
  from 1150 535; trace 522 536 556 534; idle
  fit
  export_ remove.png; export_now
  save remove.xcf
  shot remove
  made ~/work/out/remove.png ~/work/out/remove.xcf
}

# --- 5. Brighter and warmer, and changeable afterwards ---

effect() { click 1322 480; sleep 2; [ -z "$1" ] || click 1320 "$1"; sleep 0.5; } # open the list of effects on the layer, and choose the one at this height

light() { # GIMP has no adjustment layers. A filter stays on the layer as an effect, as long as "Merge filter" isn't ticked.
  # (An empty layer group with the mode "Pass through" and a filter on it works like an adjustment layer. Tried by hand, not needed here.)
  start
  pick three-horses.jpg; fit
  cmd "curves"; till "Curves"; drag 758 541 758 478; idle; click 965 811; idle             # pull the middle of the curve up, OK
  cmd "color temperature"; till "Color Temperature"; put 860 531 8000; idle; click 935 621; idle # a higher intended temperature is warmer
  export_ light-1.png; click 511 470; export_now
  save light.xcf
  key ctrl+w; sleep 2; steady                   # close it
  pick light.xcf $OUT; fit                      # and open it again
  effect 357; shot light; key Escape
  effect 396; click 1248 435; till "Curves"; drag 758 478 758 415; idle; click 965 811; idle # change the curve that is already there: brighter still
  export_ light-2.png; click 511 470; export_now
  effect; click 1207 435; sleep 1; key Escape; idle        # hide all effects
  export_ light-hidden.png; click 511 470; export_now
  made ~/work/out/light-1.png ~/work/out/light-2.png ~/work/out/light-hidden.png ~/work/out/light.xcf
}

# --- 6. Raw files ---

darkroom() { app darktable "$IN/$1"; till "darktable" 40; idle 60; } # open one raw file in darktable, started by itself
develop() { rm -f ~/work/raw/"$1".tif; key ctrl+e; local i; for i in $(seq 90); do [ -s ~/work/raw/"$1".tif ] && break; sleep 1; done; idle 90; key ctrl+q; gone "darktable"; } # export it as a picture

raw() { # GIMP can't open raw files itself and passes them to darktable. In this package darktable crashes when GIMP starts it, so it is started by hand
  pkill -x darktable; start; rm -rf ~/.config/darktable ~/.cache/darktable ~/work/raw "$IN"/*.xmp
  key ctrl+o; till "Open Image"; key ctrl+l ctrl+a; say "$IN/canon-5d-mark-4.cr2"; sleep 0.5; key Return
  till "GIMP Message" 40; shot raw-from-gimp; key Return; sleep 1; key Escape; sleep 1     # "(null) plug-in could not open image"

  darkroom canon-5d-mark-4.cr2
  click 1372 441; sleep 2; click 1561 521; sleep 1; drag 1020 533 1042 555; idle 60        # color calibration: take the white from grey square E3
  shot raw-white; click 1561 521
  click 1440 315; say exposure; sleep 2; click 1362 342; idle 30
  click 1380 433 3; say 1.7; key Return; idle 60                                           # exposure +1.7 instead of +0.7
  click 75 535; sleep 2; click 165 517; key ctrl+a; say '/home/person/work/raw/$(FILE_NAME)'; key Return; sleep 1 # export: where to
  click 260 584; sleep 1; click 289 720; sleep 2; click 260 563; sleep 1; click 289 580; sleep 1 # TIFF, 16 bit
  shot raw-darktable; develop canon-5d-mark-4
  local f; for f in canon-r6-mark-2.cr3 nikon-z6-2.nef sony-a7-3.arw fuji-x-t4.raf; do darkroom $f; shot "raw-${f%.*}"; develop "${f%.*}"; done # the others as they come

  for f in canon-r6-mark-2 nikon-z6-2 sony-a7-3 fuji-x-t4 canon-5d-mark-4; do              # and now into GIMP
    [ -s ~/work/raw/$f.tif ] || { echo "$f wasn't developed"; continue; }
    pick $f.tif ~/work/raw; fit; export_ raw-$f.png; click 511 470; export_now
  done
  shot raw
  made ~/work/out/raw-{canon-5d-mark-4,canon-r6-mark-2,nikon-z6-2,sony-a7-3,fuji-x-t4}.png
}

# --- 7. Painting with a pen ---

blank() { key ctrl+n; till "New Image"; put 700 463 2000; put 700 497 1250; click 960 624; gone "New Image"; idle; fit; } # an empty picture, 2000 by 1250
layer() { key shift+ctrl+n; till "New Layer"; key ctrl+a; say "$1"; key Return; idle; }                  # an empty layer with this name
colour() { click 116 193; till "Foreground Color"; put 940 618 "$1"; click 1034 716; gone "Foreground Color"; }
natural() { twice 160 381; key ctrl+a; say "$1"; sleep 1.5; click 110 419; sleep 0.6; }                  # a brush of the MyPaint tool, by its name
brush() { twice 130 377; key ctrl+a; say "$1"; sleep 1.5; click 130 $((401 + 28 * ${2:-0})); sleep 0.6; } # a brush of the paintbrush, by its name: the first that is found, or a later one
sweep() { # sweep left right top bottom step pressure pressure-at-the-bottom: strokes from side to side, one under the other, each a little bent
  awk -v a=$1 -v b=$2 -v t=$3 -v u=$4 -v s=$5 -v p=$6 -v e=$7 'BEGIN { srand(a + t * 7 + u)
    for (y = t; y <= u; y += s) { d = 1 - d; o = rand() * 6.28; for (k = 0; k <= 110; k++) { q = d ? k / 110 : 1 - k / 110; printf "%.1f %.1f %.3f\n", a + (b - a) * q, y + 7 * sin(o + q * 5), p + (e - p) * (y - t) / (u - t) } print "" } }' | draw
}
streaks() { # streaks left right top bottom number length pressure: short strokes here and there, light at both ends
  awk -v a=$1 -v b=$2 -v t=$3 -v u=$4 -v n=$5 -v l=$6 -v p=$7 'BEGIN { srand(a + t * 7 + u + n)
    for (i = 0; i < n; i++) { w = l * (0.5 + rand()); x = a + (b - a - w) * rand(); y = t + (u - t) * rand(); o = rand() * 6.28
      for (k = 0; k <= 50; k++) { q = k / 50; printf "%.1f %.1f %.3f\n", x + w * q, y + 5 * sin(o + q * 3), 0.05 + p * sin(q * 3.1416) } print "" } }' | draw
}
hill() { # hill height wave bend bottom step pressure: strokes along the back of a hill, one under the other, down to the bottom
  awk -v y=$1 -v h=$2 -v o=$3 -v u=$4 -v s=$5 -v p=$6 'BEGIN { srand(y)
    for (r = 0; y + r * s < u; r++) { d = 1 - d; f = 1 - r * s / (u - y + h)
      for (k = 0; k <= 130; k++) { q = d ? k / 130 : 1 - k / 130; printf "%.1f %.1f %.3f\n", 287 + 930 * q, y + r * s + f * h * (sin(o + q * 4.2) + 0.35 * sin(o * 2 + q * 11)), p * (0.85 + 0.15 * rand()) } print "" } }' | draw
}

paint() { # takes about ten minutes, because every stroke is drawn as slowly as by hand
  start
  cmd "preferences"; till "Preferences"; big; click 95 526; sleep 1; click 262 246; click 1544 970; gone "Preferences" # let mouse and pen share tool, brush and colour. Otherwise the pen keeps its own
  blank; key p; sleep 1; click 1570 145; sleep 2; click 1570 145; sleep 1; put 150 407 160     # a hard round brush. "Pressure Size" is already on
  awk 'BEGIN { for (i = 0; i <= 200; i++) printf "%.1f %.1f %.3f\n", 350 + i * 4, 520, 0.05 + 0.95 * i / 200 }' | draw
  export_ paint-pressure.png; export_now

  blank; key y; sleep 1                         # the MyPaint brushes
  natural "wet round"; put 150 416 4.6          # two colours, pressed hard
  # These brushes lose about 2 of 100 strokes. So the first ones lie so close together that one missing stroke leaves no white
  colour f8a98a; sweep 288 1216 440 640 36 0.95 0.95
  colour 2f56a0; sweep 288 1216 250 390 34 0.95 0.95
  natural "Classic Paint"; put 150 416 4.5      # and mixed where they meet, with lighter strokes that take up the wet colour
  colour f8a98a; sweep 288 1216 330 450 24 0.3 0.6
  colour 2f56a0; sweep 288 1216 300 420 24 0.5 0.3
  colour f8a98a; sweep 288 1216 300 480 30 0.2 0.5
  put 150 416 3.9; colour 2f56a0; streaks 288 1216 300 440 14 600 0.4
  colour f8a98a; streaks 288 1216 290 440 18 600 0.4
  put 150 416 2.9; colour ffd9b8; streaks 300 1200 350 540 14 330 0.5

  layer Sun; key p; sleep 1                     # the paintbrush with soft brushes: a wide glow, a smaller one, the sun
  click 1468 145; sleep 1; put 150 407 700; put 180 330 45; colour ffe9b0; echo "880 520 1" | draw
  put 150 407 420; echo "880 520 1" | draw
  click 1536 145; sleep 1; put 150 407 150; put 180 330 100; colour fff6dc; echo "880 520 1" | draw

  layer Hills; brush acryl 4; put 150 407 110   # Acrylic 05, a brush with a texture
  colour 8a7a9e; hill 600 22 0.6 800 13 1
  colour 4f5f7c; hill 668 26 3.4 800 13 1
  colour 2c4a4c; hill 738 20 1.6 808 12 1; hill 790 4 1.6 822 9 1

  layer Grass; click 1570 145; sleep 1; put 150 407 18  # a hard brush, pressed at the root and lighter towards the tip
  colour 16302c; blades 290 1214 812 170 95
  put 150 407 13; colour 47734a; blades 290 1214 818 110 85
  put 150 407 10; colour a9b565; blades 290 1214 822 50 90
  put 150 407 8; colour f3c58f; blades 700 1100 816 26 100
  fit
  export_ paint.png; export_now
  save paint.xcf
  shot paint
  made ~/work/out/paint-pressure.png ~/work/out/paint.png ~/work/out/paint.xcf
}

# --- 8. Text ---

font() { twice 150 282; key ctrl+a; say "$1"; sleep 1.5; click 158 307; put 65 311 "$2"; click 130 440; till "Text Color"; put 975 618 "$3"; click 1063 716; gone "Text Color"; } # font, size and colour

text() {
  start; drag 262 522 375 522                   # the text tool has many settings, so make their panel wider. The tools move to other places then
  pick plain.jpg; fit
  key t; sleep 1; font "Open Sans Bold" 560 ffffff
  click 150 468; sleep 1.5; click 126 528; sleep 1.5       # Style: Outlined and filled
  click 240 545; till "Fill Color"; put 975 638 17324d; click 1034 735; gone "Fill Color"; put 130 642 24; click 156 703 # a dark outline, 24 wide, round corners
  click 445 290; sleep 1; say "Open skies"; idle; key Escape
  cmd "drop shadow"; till "Drop Shadow"; put 890 504 30; put 890 532 30; put 920 560 30; put 920 672 0.6; idle; click 935 788; gone "Drop Shadow"; idle # the shadow is an effect on the text layer
  click 1440 506; key t; sleep 1                # above the photo:
  click 150 468; sleep 1.5; click 126 410; sleep 1; font "Open Sans Semi" 150 17324d  # Style: Filled
  drag 448 428 860 535; sleep 1; say "A free, open source alternative to every paid tool people rely on. Software comes first."; idle # a box, the lines break by themselves
  key Escape; click 18 91; sleep 1
  export_ text-1.png; click 511 470; export_now
  save text.xcf; key ctrl+w; sleep 2; steady    # close it
  pick text.xcf $OUT; fit                       # and open it again
  key t; sleep 1; click 500 360; sleep 1; key ctrl+a; say "Wide open skies"; idle  # click into the headline and write another one
  shot text
  key Escape; click 18 91; sleep 1
  export_ text-2.png; click 511 470; export_now
  made ~/work/out/text-1.png ~/work/out/text-2.png ~/work/out/text.xcf
}

# --- 9. Level, cut and small enough for the web ---

web() {
  start
  pick crooked.jpg; fit
  key shift+m; sleep 1; click 200 492; sleep 1.5; click 74 552; sleep 1 # the measuring tool, Clipping: Crop to result
  drag 287 775 1217 722; sleep 1; shot web-measured        # along the horizon, from the left edge of the photo to the right one
  click 137 522; idle                           # Straighten
  key shift+c; sleep 1; click 14 400; put 100 428 3:2; drag 320 253 1212 848; sleep 1; key Return; idle # cut to 3:2
  cmd "scale image"; till "Scale Image"; put 745 435 1600; click 957 684; gone "Scale Image"; idle; fit # 1600 wide
  export_ web.jpg; click 457 335; idle; put 650 267 85; idle # "Show preview in image window" also shows the size of the file. Quality 85
  click 457 540; sleep 1; shot web              # with the colour profile
  export_now
  made ~/work/out/web.jpg
}

# --- 10. Four inks ---

print_() { # GIMP keeps working in red, green and blue. It shows how the print will look, and turns the photo into inks while exporting
  start
  pick fox.jpg; fit
  cmd "soft-proof profile"; till "Soft-Proof Profile"; click 808 545; sleep 1.5; click 750 577; till "Select Destination Profile" # Select color profile from disk
  key ctrl+l ctrl+a; say "$IN/print-shop.icc"; sleep 1; key Return; gone "Select Destination Profile"; click 932 626; gone "Soft-Proof Profile"; idle
  shot print-before
  cmd "proof colors"; idle                      # show the photo as it will be printed
  key o; sleep 1; click 14 457; click 800 480; sleep 2; click 1088 159; sleep 1.5; click 1057 393; sleep 1; click 800 480; sleep 2 # the colour picker with its info window, set to CMYK
  shot print
  export_ print.tif; click 617 511; click 633 619; at 1300 880; sleep 2; shot print-export # Export as CMYK, with the colour profile
  export_now
  made ~/work/out/print.tif
}
