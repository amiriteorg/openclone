# Ten Photoshop jobs in Krita 5.3.5. One function for each job. scripts/try/hand.sh has the commands used here.
IN=~/work/in OUT=~/work/out

load() { key ctrl+o; steady 10; say "$1"; key Return; sleep 1; steady "${2:-60}"; }     # File > Open
export_() { rm -f "$1"; click 22 27; click 60 200; steady 10; say "$1"; key Return; sleep 1; steady 20; }  # File > Export
save_as() { rm -f "$1"; key ctrl+shift+s; steady 10; say "$1"; key Return; sleep 1; steady 60; }    # File > Save As
press() { at "$1" "$2"; xdotool mousedown "${3:-1}"; sleep 0.12; xdotool mouseup "${3:-1}"; sleep 0.08; }  # a slower click, for G'MIC's own window
gmic() { click 315 27; click 370 281; sleep 3; steady 30; click 450 219; key ctrl+a; say "$1"; steady 5; click 435 "${2:-286}"; steady 20; click 935 219; steady 20; }  # Filter > Start G'MIC-Qt, search for a filter and pick it

open_krita() {  # the first start takes a while, so wait until its window can be typed in and not just the picture it shows while it loads
  app ~/squashfs-root/AppRun; local i; for i in $(seq 60); do xdotool getactivewindow getwindowname 2>/dev/null | grep -q Krita && break; sleep 1; done; sleep 5; steady 60; front Krita; big; steady 20
}
panel() { click 427 27; click 450 198; steady 5; click 780 "$1"; steady 10; }          # Settings > Dockers: show or hide a panel
start() {  # on a clean desk, once: start Krita and arrange the panels. Krita remembers it, and every function below counts on it
  open_krita; load $IN/plain.jpg
  drag 1470 611 1470 900; steady 10; drag 1470 294 1470 110; steady 10; drag 1336 524 1150 524; steady 10      # more room for the layers and the picture
  panel 324; panel 702; panel 786; panel 324                                            # Brush Presets away, Specific Color Selector and Text Properties shown, Brush Presets back
  drag 1300 863 1370 200; steady 10; drag 1377 319 1377 286; steady 5; drag 1377 898 1377 912; steady 5        # Text Properties beside the other tabs at the top
  menu 315 370 281; sleep 3; steady 30; key Escape; sleep 3; steady 10                  # open the G'MIC window once: the first time its preview is on the left, after that on the right
  key ctrl+w; steady 10; key ctrl+q; sleep 4; open_krita
}

# Points on the fox and points beside it, as they lie in the window of G'MIC's "Extract Foreground".
FOX="437,136 431,165 423,190 420,225 240,150 230,200 285,200 433,142 415,180 390,215 227,265 224,310 235,360 330,200 400,380 390,320 330,300 250,415 290,465 330,515 370,530 420,540 450,280 520,290 600,298 680,302 760,302 830,340 890,400 930,460 948,530 962,610 978,690 988,770 995,850 600,420 750,450 850,450 560,540 640,540 680,540 378,590 392,660 402,725 435,600 430,690 428,735 480,600 500,690 505,765 535,600 535,690 542,765 685,580 705,630 760,680 790,740 785,830 820,740 815,825 800,650 850,700 878,740 868,780 845,825 870,835 900,750 900,850"
OUTSIDE="833,740 836,753 837,766 836,779 834,792 831,805 829,817 826,830 198,150 205,220 198,300 200,360 222,430 262,485 305,535 345,562 355,610 370,670 380,730 270,130 320,160 370,162 410,130 455,140 445,225 480,250 560,262 660,275 780,278 850,318 910,370 950,430 972,500 984,580 1000,660 1012,740 1018,840 457,600 460,680 458,745 415,762 470,785 395,755 520,798 565,800 555,590 562,690 562,760 600,575 640,580 668,610 695,660 735,705 766,750 768,800 750,840 800,862 1150,300 1150,700 100,600 100,150 700,150 650,700 200,780"
with() { xdotool keydown "$1"; shift; "$@"; xdotool keyup shift ctrl alt; sleep 0.3; }  # with shift drag 1 2 3 4: hold a key meanwhile

extract() {  # the rough cut: G'MIC, Extract Foreground, with green points on the fox and red points beside it
  gmic foreground; click 1194 829; sleep 5; steady 30
  local p; for p in $FOX; do press ${p/,/ }; done; for p in $OUTSIDE; do press ${p/,/ } 3; done
  key space; sleep 3; steady 60; key Escape; sleep 5; steady 100; click 1022 829; steady 10
}

around() { xdotool keydown ctrl; click 1212 387; xdotool keyup ctrl; sleep 2; }        # select what is on the top layer: click its little picture with ctrl
menu() { click "$1" 27; click "$2" "$3"; [ -z "$4" ] || click "$4" "$5"; sleep 2; }     # a menu, a line in it, a line in the submenu
smaller() { menu 261 325 391; say "$1"; key Return; sleep 4; }                          # Select > Shrink Selection
softer() { key shift+F6; sleep 1; say "$1"; key Return; sleep 3; }                      # Select > Feather Selection
fill() { key shift+BackSpace; sleep 3; key ctrl+shift+a; steady 10; }                   # fill the selection with the front colour, then let go of it
value() { twice "$1" "$2"; key ctrl+a; say "$3"; key Tab; }                             # type into a number field

cut_out() {
  load $IN/fox.jpg
  key ctrl+j; steady 10; extract                                                        # work on a copy, the photo stays below
  click 1340 412; key shift+Delete; steady 10
  # Fur against blue: the b channel of Lab is bright where the fox is and dark behind it, hair by hair.
  click 1300 412; key ctrl+j; steady 10
  gmic "decompose channels"; click 843 361; click 843 382; steady 10; click 1279 829; sleep 3; steady 60
  key shift+Delete; steady 10; key shift+Delete; steady 10
  menu 315 335 133 700 133; value 834 449 3; value 834 478 3; key alt+o; sleep 2; steady 20    # Filter > Blur
  key ctrl+l; sleep 2; steady 20; value 550 650 138; value 1019 650 157; steady 10; key alt+o; sleep 2; steady 20    # Filter > Adjust > Levels
  # The inside of the rough cut has to be white too: white chest, black legs, nose and ears.
  click 13 184; key d; key x
  key ctrl+shift+a; around; smaller 22; softer 8; click 1340 412; fill
  click 13 520; drag 369 263 442 373; with shift drag 250 265 330 347; with shift drag 384 652 535 816; with shift drag 696 717 825 884
  click 1340 385; menu 261 310 326 766 391; smaller 6; softer 3; click 1340 412; fill
  # The sunlit snow at the hind feet is as warm as the fur, so take it out by hand.
  key x; drag 600 840 713 890; with shift drag 700 864 772 890; with shift drag 760 879 842 890; fill; key x
  # Colour of the hair tips: take the outer rim away, more of it at the chest and the tail, and let the colours from inside grow outwards.
  click 1340 385; around; smaller 18; key ctrl+shift+i; sleep 2; key Delete; sleep 2; key ctrl+shift+a
  key ctrl+j; steady 10; around; smaller 26; key ctrl+shift+i; sleep 2; key Delete; sleep 2; key ctrl+shift+a; steady 5
  drag 230 470 372 628; with shift drag 845 770 920 890; menu 261 310 326 766 370       # Select Opaque > Subtract
  click 1340 412; key Delete; sleep 2; key ctrl+shift+a; click 1340 385; key shift+Delete; steady 10
  click 1340 385; gmic solidify; click 1279 829; sleep 3; steady 200
  # Black and white becomes the mask.
  click 1340 412; key ctrl+Prior; steady 10; menu 208 240 154 688 175; steady 10
  click 1165 439; twice 1340 385; key ctrl+a; say Fox; key Return; steady 10
  save_as $OUT/cut-out.kra; key Return; steady 60; export_ $OUT/cut-out.png; key Return; sleep 3; steady 60
  shot cut-out
  made ~/work/out/cut-out.kra ~/work/out/cut-out.png
}

brush() {  # brush "part of its name" size: pick it from the list in the toolbar
  steady 40; click 13 184; click 334 55; sleep 1; steady 5; click 480 602; key ctrl+a; say "$1"; steady 5; click 358 136; key Escape; sleep 1; twice 1048 55; key ctrl+a; say "$2"; key Return; steady 5
}
draw() { local all first; all=$(cat); first=($all); at "${first[0]%.*}" "${first[1]%.*}"; pen <<< "$all"; }      # the pen starts where the mouse is, so bring that to the first point
blades() {  # blades left right ground low high how-many tilt: one long zigzag stroke, thick at the ground and thin at the tips, from left to right
  awk -v l="$1" -v r="$2" -v g="$3" -v lo="$4" -v hi="$5" -v n="$6" -v tilt="${7:-0}" -v hard="${8:-0.6}" 'BEGIN { srand(5); for (i = 0; i < n; i++) {
    x = l + (r - l) * i / n; h = lo + (hi - lo) * rand() ^ 1.5; lean = (rand() - 0.4) * h * 0.6; y = g + tilt * i / n; step = (r - l) / n
    for (s = 0; s <= 8; s++) print x + lean * (s / 8) ^ 2, y - h * s / 8, hard * (1 - s / 8) + 0.03
    for (s = 7; s >= 0; s--) print x + step * (1 - s / 8) + lean * (s / 8) ^ 2, y - h * s / 8, hard * (1 - s / 8) + 0.03 } }' | draw
}

combine() {
  load $OUT/cut-out.kra; click 1300 385; menu 208 250 68; key ctrl+w; steady 10; load $IN/plain.jpg; menu 208 250 89; steady 20      # Copy Layer, Paste Layer: the mask comes along
  click 1300 385; menu 208 248 219 674 219; steady 20                                   # Mirror Layers Horizontally
  click 1426 85; click 13 320; steady 5; click 1168 157; click 600 400; steady 10
  with shift drag 201 178 731 531; steady 10; drag 850 700 730 745; steady 10; key Return; sleep 2; steady 20      # smaller, and to its place
  # The shadow: the shape of the fox, filled with black, laid on the ground, blurred, on a layer of its own set to Multiply.
  xdotool keydown ctrl; click 1225 414; xdotool keyup ctrl; sleep 3; click 1300 439; click 1168 893; sleep 2; click 13 184; key d; fill
  click 13 320; steady 5; click 1192 157; click 820 740; steady 10
  drag 945 608 1080 750; sleep 1; drag 697 608 830 772; sleep 1; drag 945 842 938 822; steady 10; key Return; sleep 2; steady 20
  click 13 184; menu 315 335 133 710 154; steady 5; value 834 449 22; value 834 478 22; steady 5; key alt+o; sleep 2; steady 20
  value 1352 355 62; steady 5; click 1352 322; steady 5; click 1180 298; sleep 2; steady 10
  twice 1290 439; key ctrl+a; say Shadow; key Return; steady 5
  # Grass in front of the feet: strokes of black on the mask, with the pen, that get thinner. First at the tail and the hind feet, then at the front feet.
  click 1320 412; brush "Basic-5 Size" 22; click 1320 412; key d
  wheel 730 840 up 5; steady 20; blades 552 785 853 12 65 50 -4 0.7; steady 10; blades 780 832 844 10 45 14 -20 0.7; steady 10; blades 816 948 814 12 55 28 0 0.7; steady 10; path 1 560,861 700,861 790,850 835,838; steady 20
  key 2; steady 20; wheel 865 810 up 5; steady 20; blades 716 788 822 12 50 16 0 0.7; steady 10; blades 906 1004 790 12 50 20 -30 0.7; steady 20; key 2; steady 20
  click 1290 439; save_as $OUT/combine.kra; key Return; steady 60; export_ $OUT/combine.png; key Return; sleep 3; steady 60
  shot combine
  made ~/work/out/combine.kra ~/work/out/combine.png
}

path() {  # path pressure x,y x,y …: one stroke through these points, at the same pressure
  local press=$1; shift; printf '%s\n' "$@" | awk -F, -v p="$press" 'NR > 1 { n = int(sqrt(($1 - x) ^ 2 + ($2 - y) ^ 2) / 3) + 1; for (i = 0; i < n; i++) print x + ($1 - x) * i / n, y + ($2 - y) * i / n, p } { x = $1; y = $2 } END { print x, y, p }' | draw
}
ready() { sleep 5; local i; for i in $(seq 200); do [ "$(wmctrl -l | wc -l)" -gt 1 ] || break; sleep 2; done; steady 60; }  # wait for a box like "Waiting for image operation" to go
size() { twice 1048 55; key ctrl+a; say "$1"; key Return; steady 3; }                   # brush size in the toolbar

remove() {
  load $IN/snow-fox.jpg
  click 39 404; size 150                                                                # Smart Patch: paint over the fox in one go, the rest is worked out
  path 1 333,650 352,630 385,585 395,565 440,562 480,560 485,545 512,548 512,572 495,590 440,585 400,580 370,615 368,645 385,615 407,600 407,645 415,610 450,600 470,610 482,640
  ready
  size 90; path 1 528,578 522,590 510,600 497,608; ready                                # a brown arc was left where the cheek was
  click 13 184; export_ $OUT/remove.png; key Return; sleep 3; steady 60
  shot remove
  made ~/work/out/remove.png
}

inbox() { eval "$(xdotool getactivewindow getwindowgeometry --shell)"; echo $((X + $1)) $((Y + $2)); }    # points measured from the corner of the window in front, for boxes that open in a different place each time

filter_layer() { menu 208 228 111 645 196; steady 5; click $(inbox 55 25); key Left; key Right; steady 3; click $(inbox 90 "$1"); steady 5; }    # Layer > Add > Add Filter Layer, unfold Adjust and click a line in it
named() { twice $(inbox 370 1); key ctrl+a; say "$1"; key alt+o; sleep 2; steady 10; }   # give the layer a name and press OK

light() {
  load $IN/three-horses.jpg
  # Two filter layers above the photo: Levels to brighten, Color Balance to warm.
  filter_layer 143; value $(inbox 455 265) 1.45; value $(inbox 673 265) 250; named Brighter
  filter_layer 65; value $(inbox 673 208) 6; value $(inbox 673 260) -14; named Warmer
  save_as $OUT/light.kra; steady 20; export_ $OUT/light-1.png; key Return; sleep 3; steady 60
  key ctrl+w; steady 5; windows; load $OUT/light.kra                                    # close it, open it again
  click 1300 412; key F3; sleep 2; steady 10; shot light                                # Properties of the brighter layer: the numbers are still there
  value $(inbox 133 225) 0.95; steady 10; click $(inbox 149 344); sleep 2; steady 10
  export_ $OUT/light-2.png; key Return; sleep 3; steady 60
  click 1165 385; click 1165 412; steady 10                                             # the eyes in front of both layers
  export_ $OUT/light-hidden.png; key Return; sleep 3; steady 60
  made ~/work/out/light-1.png ~/work/out/light-2.png ~/work/out/light-hidden.png ~/work/out/light.kra
}
box() { sleep 1; local i; for i in $(seq 60); do [ "$(wmctrl -l | wc -l)" -gt 1 ] && break; sleep 1; done; steady 60; }          # wait for a box to open
number() { click "$1" "$2" 3; key ctrl+a; say "$3"; key Return; }                      # number fields with a slider in them: the right button lets you type, only Return keeps it
written() { local a b i; for i in $(seq 150); do a=$b; b=$(stat -c %s "$1" 2>/dev/null); [ -n "$b" ] && [ "$b" != 0 ] && [ "$a" = "$b" ] && break; sleep 2; done; steady 20; }     # wait until a big file is complete
png() { export_ "$1"; key Return; written "$1"; }                                       # export as PNG with the settings as they are

raw_out() {  # the picture at full size with 16 bits, packed as small as Krita can, and next to it a JPEG 1600 points wide
  export_ "$1.png"; number $(inbox 359 54) 9; key alt+o; written "$1.png"
  rm -f "$1.jpg"; click 22 27; click 60 221; steady 10; say "$1.jpg"; key Return; sleep 1; steady 20       # File > Export Advanced has a page "Resize"
  click $(inbox 118 4); steady 3; value $(inbox 188 63) 1600; steady 3; key alt+o; written "$1.jpg"
}

raw() {
  load $IN/canon-5d-mark-4.cr2; box                                                     # Krita's raw box opens by itself
  click 650 488; click 580 529                                                          # White Balance: Manual
  number 645 517 5480; number 645 546 1.02                                              # found with the grey squares in the preview
  click 459 631; number 645 658 0.2; click 1119 752; sleep 4; steady 30; shot raw       # Exposure Correction, then Apply
  click 947 752; ready; raw_out $OUT/raw-canon-5d-mark-4
  local f; for f in nikon-z6-2.nef sony-a7-3.arw fuji-x-t4.raf; do                      # these with the white balance of the camera, which is what the box proposes
    key ctrl+w; steady 5; load $IN/$f; box; key Return; ready; raw_out $OUT/raw-${f%.*}
  done
  load $IN/canon-r6-mark-2.cr3; box; windows; shot raw-cr3; key Return                       # "Krita does not support this file format."
  made ~/work/out/raw-{canon-5d-mark-4,nikon-z6-2,sony-a7-3,fuji-x-t4}.{png,jpg}
}
colour() {  # the front colour in the toolbar, by its number. Waits until the box is really there
  steady 40; click 253 49; local i; for i in 1 2 3 4 5 6 7 8 9; do windows | grep -q "Select a Color" && break; sleep 1; done
  steady 5; value $(inbox 425 417) "#$1"; sleep 1; click $(inbox 366 447); sleep 1; steady 5
}
rising() { seq 0 200 | awk -v x="$1" -v y="$2" -v w="$3" '{ print x + w * $1 / 200, y, 0.05 + 0.95 * $1 / 200 }' | draw; }    # one stroke with pressure from 0.05 to 1.0
scrub() {  # scrub top bottom rows pressure pressure-at-the-end: from side to side over the whole picture, like filling a wall
  awk -v t="$1" -v b="$2" -v n="$3" -v p="$4" -v q="${5:-$4}" 'BEGIN { for (i = 0; i <= 20; i++) print 315 - 12 * i, t, p; for (r = 0; r < n; r++) for (i = 0; i <= 90; i++) {
    x = r % 2 ? 1128 - 12 * i : 75 + 12 * i; print x, t + (b - t) * (r + i / 90) / n + 4 * sin(i / 7 + r), p + (q - p) * (r + i / 90) / n } }' | draw
}
hill() {  # hill height swing waves phase from to rows pressure: strokes that follow the top of a hill, the first ones at its edge
  awk -v h="$1" -v a="$2" -v w="$3" -v f="$4" -v o="$5" -v e="$6" -v n="$7" -v p="$8" 'BEGIN { srand(h); for (r = 0; r < n; r++) { for (i = 0; i <= 110; i++) {
    x = r % 2 ? 1128 - 9.8 * i : 75 + 9.8 * i; d = o + (e - o) * r / n; y = h + a * sin(x / w + f) + a * 0.4 * sin(x / w * 2.7 + f * 2) + a * 0.12 * sin(x / w * 9 + f) + d
    print x, y, p * (0.75 + 0.25 * rand()) }; print "" } }' | draw
}
grass() {  # grass from to low high how-many seed: every blade is one stroke, hard at the ground and ending in nothing
  awk -v l="$1" -v r="$2" -v lo="$3" -v hi="$4" -v n="$5" -v seed="$6" 'BEGIN { srand(seed); for (i = 0; i < n; i++) {
    x = l + (r - l) * rand(); h = lo + (hi - lo) * rand() ^ 1.6; lean = (rand() - 0.35) * h * 0.8; y = 872 - 6 * rand(); hard = 0.35 + 0.6 * rand()
    for (s = 0; s <= 12; s++) print x + lean * (s / 12) ^ 2.2, y - h * s / 12 * (1 - 0.12 * (s / 12) ^ 3), hard * (1 - s / 12) ^ 0.8 + 0.015
    print "" } }' | draw
}
layer() { steady 40; click 1168 894; sleep 1; steady 5; twice 1290 385; key ctrl+a; say "$1"; key Return; sleep 1; }    # a new layer on top, with a name

paint() {
  key ctrl+n; sleep 2; steady 5; value 830 326 2000; value 830 355 1250; click 969 702; sleep 2; steady 10    # a new picture
  click 13 184; brush "Basic-5 Size" 150; key d; rising 200 545 800; steady 10
  png $OUT/paint-pressure.png
  key Delete; steady 5; twice 1290 385; key ctrl+a; say Sky; key Return
  # Sky: peach everywhere, then blue from above with less and less pressure, so the wet brush mixes more and more of the peach into it. At the end one pass with a brush that only blends.
  brush "Wet Paint" 260; colour f6b98a; scrub 200 870 12 0.9; colour 35609a; scrub 185 585 10 0.9 0.03
  brush "Blender Blur" 260; scrub 220 600 6 0.6
  layer Sun; brush "Airbrush Soft" 900; colour ffdca0; path 0.5 760,545 770,545; path 0.5 760,545 770,545; path 0.5 760,545 770,545
  size 420; colour fff0c0; path 0.7 760,545 766,545; path 0.7 760,545 766,545; path 0.7 760,545 766,545
  brush "Airbrush Soft" 170; colour fffbe8; path 1 758,545 762,545 760,547 758,545 762,545; path 1 758,545 762,545 760,547; path 1 758,545 762,545 760,547; steady 10
  layer Hills; brush "Dry Brushing" 90
  colour 8a7a94; hill 585 26 150 0.4 0 150 12 0.9; steady 20
  colour 5b5f7d; hill 640 30 120 2.1 0 150 12 0.9; steady 20
  colour 34455a; hill 715 24 170 4.0 0 190 16 0.95; steady 20
  layer Light; brush "Dry Brushing" 60; colour f0b48c; hill 577 26 150 0.4 0 14 2 0.28; colour c98f86; hill 634 30 120 2.1 0 14 2 0.3; colour 8d7f8a; hill 709 24 170 4.0 0 14 2 0.3; steady 20
  layer Grass; brush "Basic-5 Size" 16; colour 24353a; grass 74 1130 70 190 170 1; colour 3f5a45; grass 74 1130 40 160 170 2; colour 8a9a55; grass 74 1130 30 140 110 3; colour e8bd78; grass 74 1130 40 170 45 4; steady 30
  key ctrl+shift+a; shot paint
  save_as $OUT/paint.kra; steady 20; png $OUT/paint.png
  made ~/work/out/paint-pressure.png ~/work/out/paint.kra ~/work/out/paint.png
}

fit() { menu 105 200 217 534 280; steady 5; }                                           # View > Zoom, Rotate, and Mirror > Fit to View
letters() {  # letters size line-in-the-list: size and style for the next text, in the Text Properties panel. The font is Open Sans
  click 1195 85; click 1226 122; steady 3; twice 1348 207; key ctrl+a; say "$1"; key Return; steady 3
  twice 1400 252; key ctrl+a; say "Open Sans"; key Return; steady 5; click 1400 297; steady 5; click 1295 "$2"; steady 5
}
wide_text_panel() { drag 1377 286 1377 640; steady 10; }                                 # make the Text Properties panel higher, the layers panel gets lower
low_text_panel() { drag 1377 640 1377 286; steady 10; }

text() {
  load $IN/plain.jpg; wide_text_panel
  # The headline: click, then type.
  colour ffffff; menu 208 228 111 645 175; steady 5; click 39 100; letters 160 372      # a new vector layer, the text tool, Extrabold
  click 150 330; steady 5; say "Open skies"; steady 10; click 13 184; fit
  # Outline and shadow belong to the layer, not to the letters: Layer > Layer Style.
  twice 1290 739; key ctrl+a; say Headline; key Return; steady 5
  click 208 27; click 256 371; sleep 2; steady 10
  click 363 341; click 400 341; steady 5; number 890 216 16; number 890 300 100; click 900 273; sleep 1; steady 5; click 757 675; steady 5       # Stroke: 16 points, Normal
  click 890 405; sleep 2; steady 5; value 965 642 "#1f3350"; steady 3; click 904 671; sleep 1; steady 5
  click 363 187; click 420 187; steady 5; number 900 301 60; number 900 359 45; number 900 245 70; steady 5; click 1102 786; sleep 1; steady 10       # Drop Shadow
  # The paragraph: draw a box, then type. The lines break by themselves.
  colour 1f3350; menu 208 228 111 645 175; steady 5; click 39 100; letters 40 347
  drag 156 400 640 560; steady 5; say "A free, open source alternative to every paid tool people rely on. "; steady 10; say "Software comes first."; steady 10
  click 13 184; fit; twice 1290 739; key ctrl+a; say Paragraph; key Return; steady 5
  save_as $OUT/text.kra; steady 20; png $OUT/text-1.png; shot text-1
  # Close it, open it again, and change the words.
  key ctrl+w; steady 5; windows; load $OUT/text.kra
  click 1290 766; click 39 100; click 300 300; steady 5; key ctrl+a; say "Wide open skies"; steady 10
  click 13 184; steady 10; shot text; png $OUT/text-2.png
  low_text_panel; click 1426 85                                                         # the panels as they were
  made ~/work/out/text-1.png ~/work/out/text-2.png ~/work/out/text.kra
}

web() {
  load $IN/crooked.jpg; click 39 463; click 1426 85; steady 5                           # the measuring tool; its answer is in Tool Options
  drag 520 798 1125 757; steady 5; shot web-measure                                     # along the horizon, from the horse to the right edge: "Angle: 3.9"
  menu 155 182 198 680 198; steady 5; value 790 554 3.9; steady 3; click 834 632; sleep 3; steady 30      # Image > Rotate > Rotate Image: right, by the angle just measured
  click 13 346; steady 5; fit; drag 119 212 1072 850; steady 5                          # crop: draw the frame first,
  value 1495 205 1.5; steady 3; click 1563 205; steady 10; shot web-crop                # then set the ratio to 1.5 and lock it
  twice 600 500; sleep 3; steady 20
  key ctrl+alt+i; sleep 2; steady 10; value 735 362 1600; steady 5; click 904 684; sleep 3; steady 20; fit    # Image > Scale Image To New Size
  shot web
  export_ $OUT/web.jpg; shot web-saving; key Return; written $OUT/web.jpg               # quality 80, as proposed. The box doesn't show how big the file will be
  made ~/work/out/web.jpg
}

print_() {
  load $IN/fox.jpg
  # First the look of the print: Image > Properties > Softproofing, add the profile of the print shop with the small button and choose it, then View > Soft Proofing.
  menu 155 200 47; steady 5; click $(inbox 307 4); steady 3; click $(inbox 28 33); click $(inbox 437 103); sleep 2; steady 5; say "$IN/print-shop.icc"; key Return; sleep 2; steady 5
  click $(inbox 250 103); sleep 1; key Down; key Return; steady 5; shot print-profile; key alt+o; steady 10
  key ctrl+y; sleep 5; steady 20; shot print-preview; key ctrl+shift+y; sleep 5; steady 20; shot print-out-of-reach      # and the colours the inks can't reach, in green
  key ctrl+shift+y; key ctrl+y; sleep 3; steady 10
  # Then the four inks: Image > Convert Image Color Space, with the same settings as the preview.
  menu 155 254 89; steady 5; click 835 340; sleep 1; click 650 283; sleep 1; click 820 397; sleep 1; key Down; key Return; click 564 504; click 552 591; steady 5
  shot print-convert; click 950 678; sleep 3; steady 60
  click 39 378; click 700 480; click 1531 85; steady 5; click 1583 129; steady 10       # the colour sampler on the fox's back, and the inks of that point in per cent
  shot print
  export_ $OUT/print.tif; key Return; written $OUT/print.tif
  made ~/work/out/print.tif
}

psd() {
  # layer-types.psd: Krita asks whether text should stay text. Yes.
  load $IN/layer-types.psd; windows; key Return; sleep 2; steady 60; shot psd-layer-types
  png $OUT/layer-types.png; save_as $OUT/layer-types-saved.psd; key Return; sleep 2; steady 60; key ctrl+w; steady 10
  load $IN/layer-comps.psd; key Return; sleep 2; steady 60
  export_ $OUT/layer-comps.png; click $(inbox 193 162); steady 3; shot psd-export; key Return; written $OUT/layer-comps.png       # take the tick from "Force convert to sRGB", so the file keeps the colours of the PSD
  # The headline isn't text in this file but a drawn shape. So: delete the shape, and type new text on the same layer, which keeps its shadow.
  click 1300 440; click 13 100; click 900 900; key ctrl+a; steady 5; key Delete; steady 10
  click 1195 85; wide_text_panel; colour ffffff; click 39 100; letters 34 347; click 234 243; steady 5; say "OPEN CLONE"; steady 5; key ctrl+a; steady 5
  click 1340 616; steady 5; say letter; steady 5; click 1260 591; steady 5; twice 1348 342; key ctrl+a; say 1.8; key Return; steady 5       # Add Property: Letter Spacing
  click 13 184; low_text_panel; twice 1300 440; key ctrl+a; say "OPEN CLONE"; key Return; steady 5
  save_as $OUT/layer-comps-changed.psd; key Return; sleep 2; steady 60; shot psd
  made ~/work/out/layer-comps-changed.psd ~/work/out/layer-comps.png ~/work/out/layer-types-saved.psd ~/work/out/layer-types.png
}
