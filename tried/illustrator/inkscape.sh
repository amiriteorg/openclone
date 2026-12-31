# The steps in Inkscape 1.4.4 and Scribus 1.6.7, one function for each job. scripts/try/hand.sh has the commands used here.
# Points are places on the screen, 1600 by 1000. Numbers in millimetres are the plan's, from badge.py.
IN=~/work/in OUT=~/work/out

till() { # wait for a window. Without it the steps make no sense, so stop
  local i; for i in $(seq "${2:-30}"); do windows | grep -q "$1" && { sleep 0.5; steady 20; return; }; sleep 1; done
  echo "The window \"$1\" didn't open."; exit 1
}
gone() { # wait until it is closed
  local i; for i in $(seq "${2:-60}"); do windows | grep -q "$1" || { sleep 0.5; steady 20; return; }; sleep 1; done
  echo "The window \"$1\" didn't close."; exit 1
}
number() { click "$1" "$2"; key ctrl+a; say "$3"; key Tab; }  # type into a number field. The keyboard stays in the fields after this, so single keys such as 5 or Home would end up there
place() { number 573 106 "$1"; number 712 106 "$2"; number 857 106 "$3"; number 1041 106 "$4"; sleep 0.5; }  # left, top, width and height of what is selected
page() { key ctrl+shift+d; till "Document Properties"; number 650 350 "$1"; number 650 388 "$2"; steady 10; click 1072 187; gone "Document Properties"; }  # its size

start() { # an Inkscape that has never been used, with an empty page of 100 by 100 millimetres
  pkill -f 'Inkscape/usr/bin/inkscape'; sleep 2; rm -rf ~/.config/inkscape ~/.cache/inkscape ~/.local/share/recently-used.xbel
  app ~/Inkscape/AppRun; sleep 3; steady 60
  click 1099 801; steady 20; click 812 413; steady 10; click 471 801; click 1063 801; till "New document" 60; big; steady 20
  page 100 100
  key ctrl+shift+p; till "Preferences"; click 578 301; steady 5   # measure shapes, not the thickness of their lines
  click 414 649; steady 5; click 566 513; steady 5; click 1248 144; gone "Preferences"          # and always measure from the first page
  key 5; steady 10
}
bring() { key ctrl+i; till "Select file"; say "$1"; sleep 0.5; key Return; sleep 2; steady 20; click 943 610; sleep 2; steady 20; }  # a picture, put into the file
save() { rm -f "$OUT/$1"; key ctrl+shift+s; till "Select file to save"; key ctrl+a; say "$OUT/$1"; sleep 0.5; key Return; gone "Select file to save"; made "$OUT/$1"; }

trace() { # the pencil lines become shapes, and the photo goes away
  start; bring "$IN/sketch.jpg"; place 0 0 100 100; steady 10
  key shift+alt+b; steady 30
  number 1525 279 0.55; number 1525 364 100; steady 30; shot trace-before  # darker than 0.55 counts as pencil, and spots of up to 100 points are dirt
  click 1382 901; sleep 2; steady 60; key exclam Delete; steady 20; shot trace-after  # "!" selects everything else, which is the photo
  save trace.svg
}

# --- Drawing. Every shape starts as a rough one next to the page, and then gets its place and size in numbers ---
DARK=10332b MINT=5db597 RED=e5532d PAPER=f4ecd8
sum() { awk "BEGIN { printf \"%.4g\", $1 }"; }
mm() { awk "BEGIN { printf \"%d %d\", 216.5 + 7.36 * $1, 162.5 + 7.36 * $2 }"; }                   # a place on the page, in millimetres, as a point on the screen
spot() { at $(mm "$1" "$2"); }                                                                  # the mouse over that place
add() { xdotool keydown shift; for point in "$@"; do spot ${point/,/ }; xdotool click 1; sleep 0.5; done; xdotool keyup shift; sleep 0.3; }  # select more: add 41,52 44,53
frame() { xdotool keydown shift; drag $(mm "$1" "$2") $(mm "$3" "$4"); xdotool keyup shift; sleep 0.3; }  # select everything inside a frame: left, top, right, bottom
ink() { number 1544 799 "${1}ff"; sleep 0.3; }                                                  # the colour of what is selected. The next shapes get it too
oval() { click 14 275; drag 980 300 1060 380; click 891 106; click 14 145; place "$(sum "$1 - $3")" "$(sum "$2 - $3")" "$(sum "2 * $3")" "$(sum "2 * $3")"; }  # middle and radius
box() { click 14 243; drag 980 300 1060 380; click 14 145; place "$1" "$2" "$3" "$4"; click 14 243; number 430 106 "$5"; number 578 106 "$5"; click 14 145; }  # left, top, width, height, roundness

badge() { ring; rays; robot; face; click 14 145; spot 2 2; xdotool click 1; sleep 0.5; key Delete; steady 10; key Escape; shot badge-done; save badge.svg; }

ring() { # the sketch lies under everything
  start; bring "$IN/sketch.jpg"; place 0 0 100 100; key Escape
  click 14 275; drag 980 300 1060 380; click 1196 217; steady 10; key Delete  # the first shape has no colour yet, and this one gives it
  oval 50 50 48; ink $DARK; oval 50 50 46; ink $PAPER; oval 50 50 45.5; ink $DARK; oval 50 50 35; ink $PAPER
}
rays() { # two slices of a circle, opposite each other, become one shape. Its middle is the middle of the badge, so copies can turn around it
  oval 50 50 35; ink $MINT; click 14 275; number 522 106 7.5; number 662 106 22.5; key ctrl+d; number 522 106 187.5; number 662 106 202.5
  click 14 145; add 74,56.4; key ctrl+plus; steady 10
  key alt+d; key bracketright bracketright
  local i; for i in 1 2 3 4; do key ctrl+d; key bracketright bracketright; done
}
robot() {
  box 49.4 24.5 1.2 8 0; ink $DARK; box 29 40 4.5 8 1; box 66.5 40 4.5 8 1; box 44 57 12 2.6 1.3; box 45 60 10 2.6 1.3; box 44 63 12 2.6 1.3
  box 27 66 46 30 6; ink $RED; oval 50 50 35; add 31,92; key ctrl+asterisk; steady 10  # only the part of the body inside the ring stays
  box 33 32 34 25 5; oval 28 44 2; oval 72 44 2
  oval 50 22.5 2.6; oval 9 50 1.5; oval 91 50 1.5
  oval 50 73.5 1.6; ink $MINT; oval 55.5 73.5 1.6; oval 61 73.5 1.6
}
face() {
  oval 42 42 5; ink $PAPER; oval 58 42 5; oval 38 76 4
  oval 43 42.6 2.2; ink $DARK; oval 59 42.6 2.2; box 48 78 15 1.4 0.7; box 48 80.6 13 1.4 0.7; box 41 50 18 4.4 1.2
  box 42.6 51 1.9 2.4 0.5; ink $PAPER; box 45.7 51 1.9 2.4 0.5; box 48.8 51 1.9 2.4 0.5; box 51.9 51 1.9 2.4 0.5; box 55 51 1.9 2.4 0.5
  add 43.5,52 46.6,52 49.7,52 52.8,52; key ctrl+plus; steady 5
  frame 40 49 60 55.4; key ctrl+minus; steady 10  # the five bars are one shape now, and that is cut out of the mouth. A click next to them would hit the bars
}

lettering() { # needs what "badge" left open
  words "TIN ROBOT REPAIR" 36.9
  words "OPEN ALL NIGHT" 43.9 lower
  shot lettering; save badge.svg
}
words() { # words TEXT RADIUS [lower]: words on a circle. A circle begins at the right and turns clockwise, and its middle is half a turn on
  oval 50 50 "$2"; click 1196 217; steady 5; ink $PAPER
  [ -z "${3:-}" ] || { key h; sleep 0.5; }  # turned over it runs the other way, so the letters stand inside it
  click 231 106; steady 5                   # a quarter turn brings the middle to the top, or to the bottom
  click 14 502; click 980 220; say "$1"; key ctrl+a
  click 150 106; key ctrl+a; say "Bebas Neue"; key Return; steady 10
  click 424 106; sleep 1; steady 5; click 316 229; steady 10          # bold
  click 485 106; key ctrl+a; say 28.35; key Return; steady 10          # 10 mm, so a capital is 7 mm high
  click 893 106; steady 5; click 1465 106; sleep 1; number 1105 160 4.5; key Escape; steady 5  # in the middle, and some air between the letters
  click 14 145; key 5; steady 10; add 50,50; click 303 31; sleep 1; click 349 132; steady 20
  key Escape; click $(mm 50 50); steady 5; click 1168 217; steady 10; key Escape  # the circle itself needn't be seen
}

open_() { key ctrl+o; till "Select file"; say "$1"; sleep 0.5; key Return; sleep 2; gone "Select file"; big; steady 30; }
sheet() { click 22 106; steady 10; click 150 106; key ctrl+a; say "$1"; key Return; steady 10; number 668 106 "$2"; steady 5; }  # one more page in the file: size and name
write() { # write TEXT COLOUR LEFT TOP WIDTH: a line of big letters, as wide as asked for
  click 14 502; click 980 700; say "$1"; key ctrl+a
  click 150 106; key ctrl+a; say "Bebas Neue"; key Return; steady 10; click 424 106; sleep 1; steady 5; click 316 229; steady 10; key Escape
  click 14 145; steady 5; click 1196 217; steady 5; ink "$2"
  click 959 106; number 857 106 "$5"; click 959 106; number 573 106 "$3"; number 712 106 "$4"; click 361 106; steady 5  # with the lock closed the height follows
}
copy() { click $(mm 50 45); steady 5; key alt+d; steady 5; place "$1" "$2" "$3" "$3"; click 361 106; steady 5; }      # a linked copy of the badge on top: left, top, size
fit() { click 579 65; steady 10; }                                         # show the whole page
first() { click 1138 982; steady 5; click 1138 982; steady 5; }            # two pages back, to the badge
sizes() { # a card and a poster as extra pages of the same file. They stand to the right of the badge, 10 mm apart
  start; open_ "$OUT/badge.svg"; key 5; steady 10; click 14 145
  frame 14 14 86 86; key ctrl+g; steady 5; key alt+d; steady 5; place 91 -30.5 525 525; key Escape  # everything inside the ring becomes a group, and a linked copy of it, seven and a half times as large, the picture of the poster
  frame 0 0 100 100; key ctrl+g; steady 5; box 205 0 297 420 0; key ctrl+a; steady 5; xdotool keydown shift; click $(mm 50 45); xdotool keyup shift; steady 5
  key ctrl+m; steady 5; key Escape                                                                      # Set Clip: what stands out of the page is hidden
  fit; click 14 863; steady 10; sheet 85x55mm card; sheet 297x420mm poster
  first; number 668 106 badge; click 14 145; fit
  box 110 0 85 55 0; click 1196 217; steady 5; ink $DARK; first; fit; copy 115 9 37; first; fit
  write "TIN ROBOT" $PAPER 158 10.5 30; first; fit; write "REPAIR" $PAPER 158 19.5 30; first; fit
  write "12 COG LANE" $MINT 158 36 14; first; fit; write "555 0142" $MINT 158 40.5 10; first; fit
  poster; click 1254 982; click 1254 982; steady 5; fit; shot poster
  mkdir -p "$OUT/sizes"; key ctrl+shift+e; sleep 2; steady 20; click 1343 184; steady 20; click 1517 219; steady 10
  click 1371 778; steady 10; click 1371 778; steady 10; number 1487 627 300    # three formats for each page, and the first is a picture of 300 dots an inch
  click 1340 680; key Down Down Return; steady 5; click 1340 733; key Down Down Down Return; steady 5  # the others are SVG and PDF
  click 1380 822; key ctrl+a BackSpace; number 1390 861 "$OUT/sizes"; steady 5; shot sizes; click 1371 900; sleep 3; steady 60
  local page kind; for page in badge card poster; do for kind in png svg pdf; do made "$OUT/sizes/$page.$kind"; done; done
  save pages.svg
}
poster() { # paper under the robot, and a dark floor for the words
  box 205 0 297 420 0; click 1196 217; steady 5; ink $PAPER; click 484 106; steady 5; first; fit
  box 205 296 297 124 0; ink $DARK; first; fit
  write "LOOSE SCREW?" $PAPER 225 311 257; first; fit; write "COME IN. WE NEVER SLEEP." $MINT 225 363 257; first; fit; write "12 COG LANE" $PAPER 225 397 46; first; fit
}

cog() { # four bars across each other and a circle become one shape, and a hole is cut out of it. Alone on the page, so ctrl+a means just these
  box -18.95 1.85 2.4 10 0.4; click 1196 217; steady 5; ink $MINT
  local i; for i in 1 2 3; do key ctrl+d; key bracketright bracketright bracketright; done; steady 5   # each turned by 45 degrees more
  oval -17.75 6.85 3.7; key ctrl+a ctrl+plus; steady 5; oval -17.75 6.85 1.7; key ctrl+a ctrl+minus; steady 5
}
pattern() { # the head from the badge and a cog, on a sheet of 200 by 200. Tiles of 25 begin outside the sheet, so that it's covered up to its edges
  start; open_ "$OUT/badge.svg"; fit; click 14 145; frame 24 18 76 57.4; steady 5; key ctrl+c ctrl+w; sleep 2; steady 20
  front "New document"; big; page 200 200; fit; cog; key Escape
  key ctrl+v; steady 10; key ctrl+g; steady 5; place -37.25 -11.57 17 13.14                                                            # the head goes to its tile
  box -37.5 -12.5 25 25 0; click 1168 217; steady 5; key ctrl+a ctrl+g; steady 5                                                       # an invisible square says how large a tile is
  click 59 31; sleep 1; click 86 284; sleep 1; click 536 309; till "Tiled Clones"
  number 690 664 9; number 811 664 11; steady 5; shot tiles; click 1047 770; sleep 2; steady 30; click 1089 229; gone "Tiled Clones"
  box 0 0 200 200 0; click 1196 217; steady 5; ink $PAPER; click 484 106; steady 10; key Escape
  shot pattern; save pattern.svg
  click 92 158; steady 5; key Delete; steady 5                                   # the first copy lies exactly on the original
  click 400 240; steady 5; key shift+d; sleep 2; click 497 65; steady 10         # from any other copy to the original, and close to it
  xdotool keydown ctrl; click 472 420; xdotool keyup ctrl; steady 5; ink $MINT; fit; shot pattern-changed; save pattern-changed.svg
}

first() { # not one of the jobs: the three steps that the article gives a beginner, exactly as it says them. The words on top would lose their font
  start; open_ ~/badge-to-edit.svg; click 14 501; sleep 1; click 567 825; sleep 1; key ctrl+a; sleep 0.5; say "FREE COFFEE"; steady 10
  click 14 145; sleep 0.5; click 583 415; sleep 1; click 157 956; steady 10
  click 19 31; sleep 1; click 57 335; sleep 2; steady 10; number 1265 291 1200; click 1255 855; key ctrl+a; say badge.png; sleep 0.5; click 1371 901; made ~/badge.png
}

# --- The print shop's file, in Scribus ---
till_at() { till "$1" "${4:-30}"; wmctrl -r "$1" -e "0,$2,$3,-1,-1"; sleep 0.8; steady 5; }  # wait for a window and put it where the clicks below expect it, because it can open anywhere
press() { # a Scribus that has never been used, with a page of 100 by 100 and 3 millimetres of spare edge
  pkill -f scribus/usr; sleep 2; rm -rf ~/.config/scribus ~/.local/share/scribus
  app ~/scribus/AppRun; till_at "New Document" 429 207 90
  click 1049 411; sleep 1; say Milli; key Return; steady 5; number 1040 352 100; number 1040 382 100
  local y; for y in 518 548 578 608; do number 710 $y 0; done; click 592 455; steady 5; for y in 489 519 549 579; do number 710 $y 3; done
  click 1015 693; gone "New Document"; front Scribus; big; steady 15; key ctrl+0; steady 10
  key F2; till Properties; wmctrl -r Properties -e 0,10,100,300,840; sleep 1; front "Scribus 1"; steady 5
}
vector() { # File, Import, Get Vector File, and a click where it goes
  click 36 29; sleep 1; click 70 285; sleep 1.5; click 431 354; till "^Open"; say "$1"; sleep 1; key Return; gone "^Open"; click 1000 500; sleep 2; steady 15
}
named() { # named ROW NAME: a colour from the drawing becomes an ink with a name. "Is Spot Color" gives it a printing plate of its own
  click 766 "$1"; sleep 0.5; click 929 362; till_at "Edit Color" 508 321; number 616 369 "$2"; click 616 426; sleep 1; say C; key Return; steady 5
}
done_() { click 569 597; gone "Edit Color"; }
pdf() { rm -f "$OUT/$1.pdf"; click 175 54; till_at "Save as PDF" 491 169; number 750 220 "$OUT/$1.pdf"; }
print_() {
  start; open_ "$OUT/badge.svg"; fit; key ctrl+a ctrl+shift+c; steady 20; save badge-shapes.svg   # the letters become shapes
  press
  vector "$OUT/sizes/badge.svg"; shot words-fell-off; key Delete; steady 5                         # as it is, with its text: the words fall off their circles
  vector "$OUT/badge-shapes.svg"; number 205 246 2; number 205 273 2; steady 5
  click 482 54; drag 400 300 600 500; steady 5; number 205 246 -3; number 205 273 -3; number 205 300 106; number 205 327 106; click 63 493; steady 5  # a background that runs into the spare edge
  click 72 29; sleep 1; click 135 404; till_at "Colors and Fills" 593 283
  named 334 "Dark green"; click 524 454; done_; named 351 Mint; click 524 454; done_; named 351 Red; click 524 454; done_
  named 351 Paper; local y; for y in 507 537 567 597; do number 1037 $y 0; done; done_; shot inks   # cream is the paper itself, so there it prints nothing
  click 929 646; gone "Colors and Fills"; click 166 591; steady 5; click 99 723; steady 5; click 86 618; steady 5; click 101 675; steady 5            # mint, without a line around it
  key ctrl+shift+a; steady 5; shot scribus
  pdf print-web; click 971 790; gone "Save as PDF"; made "$OUT/print-web.pdf"                      # with the settings as they are, which are meant for a screen
  pdf print; click 857 318; steady 5; click 938 382; sleep 1; key Down Return; steady 5            # for a printer
  click 925 318; steady 5; click 530 381; steady 5; shot marks; click 971 790; gone "Save as PDF"; made "$OUT/print.pdf"                                # with crop marks
}
