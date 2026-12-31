# The steps in FreeCAD 26.3 and Blender 5.3.1, one function for each step of the plan. scripts/try/hand.sh has the commands used here.
# Points are places on the screen, 1600 by 1000. Numbers in millimetres are the plan's, from plan.py.
OUT=~/work/out

till() { # wait for a window. Without it the steps make no sense, so stop
  local i; for i in $(seq "${2:-30}"); do windows | grep -q "$1" && { sleep 0.5; steady 20; return; }; sleep 1; done
  echo "The window \"$1\" didn't open."; exit 1
}
gone() { # wait until it is closed
  local i; for i in $(seq "${2:-60}"); do windows | grep -q "$1" || { sleep 0.5; steady 20; return; }; sleep 1; done
  echo "The window \"$1\" didn't close."; exit 1
}
accept() { local i; for i in 1 2 3 4 5; do windows | grep -q "$1" || return 0; key Return; still; done; gone "$1" 1; }  # Return, until the window is gone. The first one is often lost
still() { # wait until the screen stands still and FreeCAD waits for the next hand movement
  local a b one two main quiet=0 i; main=$(pgrep -xo freecad); main=/proc/$main/task/$main
  a=$(import -window root rgb:- | md5sum); one=$(awk '{ print $14 + $15 }' "$main/stat")
  for i in $(seq 1500); do
    sleep 0.08; b=$(import -window root rgb:- | md5sum); two=$(awk '{ print $14 + $15 }' "$main/stat")   # what its window did until now, in hundredths of a second
    if [ "$a" != "$b" ] || [ $((two - one)) -gt 2 ]; then quiet=0; else quiet=$((quiet + 1)); [ $quiet -lt 3 ] || return 0; fi
    a=$b; one=$two
  done
}
field() { # type over a number. One that begins with "=" is a formula, and a window opens for it
  click "$1" "$2"; key ctrl+a; [[ $3 == =* ]] || { say "$3"; key Tab; return; }
  say =; till "Expression Editor"; say "${3#=}"; still; agree      # first the window, or the first letters stay in the field
}
agree() { wmctrl -r "Expression Editor" -e 0,400,300,350,220; sleep 0.5; still; click 697 499; gone "Expression Editor" 10; }   # always the same size, or its button is somewhere else each time

begin() { # a FreeCAD that has never been used, with an empty file and the six numbers of the engine
  local old; for old in $(pgrep -x freecad); do kill "$old"; done; sleep 2
  rm -rf ~/.config/FreeCAD ~/.local/share/FreeCAD ~/.cache/FreeCAD
  app ~/freecad/AppRun; steady 60; big; steady 20
  click 1164 590; steady 20; click 1446 726; steady 20; key ctrl+n; steady 20   # the dark look
  key ctrl+comma; till Preferences 120; click 411 639; steady 10; click 1113 626; sleep 0.5; key End Return; steady 5; click 1013 892; gone Preferences  # type positions too while drawing
  click 24 28; still; click 99 364; till "Document Information"; click 860 559; still; click 710 845; still; click 932 716; gone "Document Information"   # public domain. By itself the file says "All rights reserved"
  click 1004 57; till "Add Property"
  number crank 8; number reach 40; number shaft 34; number port 15; number crown 19; number wheel 72
  click 950 553; gone "Add Property"; click 600 700; sleep 0.5
}
number() { click 812 445; key ctrl+a; say "$1"; field 800 475 "$2"; click 838 553; sleep 0.5; }

# --- Parts. Each is a "body" of its own in the same file ---
part() { # part 1 Frame: a new body, and its name. The number is its row in the list on the left
  click 600 700; sleep 0.5; click 27 96; still; twice 180 651; key ctrl+a; say "$2"; key Return; still
}
ready() { click 88 $((198 + 18 * $1)); key Left; key space; still; click 600 700; }  # ready 1: fold the part away and hide it, so that the next one has the view for itself

# --- Sketches. Every place and size is typed. The mouse only says in which direction a shape grows ---
sketch() { # sketch XZ -8: on the plane that is seen from the top (XY), from the front (XZ) or from the right (YZ), and so far in front of it
  local row; case $1 in XY) row=575 ;; XZ) row=589 ;; YZ) row=603 ;; esac
  click 61 96; still; click 1030 520; still; click 1160 $row; still
  [ "${2:-0}" = 0 ] || field 1370 854 "$2"; still; click 1294 335; still; still
}
box() { # box LEFT BOTTOM WIDTH HEIGHT
  at 700 700; key g r; sleep 0.4; at 710 690; sleep 0.4; say "$1"; key Tab; say "$2"; key Return; still
  at 1000 200; sleep 0.4; say "$3"; key Tab; say "$4"; key Return; still; key Escape; still
}
round() { # round X Y DIAMETER
  at 700 700; key g c; sleep 0.4; at 710 690; sleep 0.4; say "$1"; key Tab; say "$2"; key Return; still
  at 1000 200; sleep 0.4; say "$3"; key Return; still; key Escape; still
}
formula() { # formula 3 "VarSet.crank": the third measure in the list follows the numbers of the engine. -1 is the last one, in a list of eight or more
  if [ "$1" -gt 0 ]; then twice 1240 $((458 + 26 * $1)); else click 1340 484; key End; sleep 0.5; twice 1240 $((666 + 26 * $1)); fi; till Insert; key ctrl+a; say =; till "Expression Editor"; say "$2"; sleep 1; still
  click 1015 540; still; accept Insert
}
leave() { click 1294 296; still; }  # close the sketch
pad() { click 257 96; still; field 1450 504 "$1"; still; click 1294 335; still; }        # pad 8: give the sketch a depth, towards the one who looks at it
carve() { click 486 96; still; field 1450 504 "$1"; still; [ -z "${2:-}" ] || click 1128 572; still; click 1294 335; still; }  # carve 3: away from the one who looks at it. carve 3 back: the other way

HIGH="VarSet.shaft + VarSet.reach + VarSet.port * cos(asin(VarSet.crank / VarSet.reach))"
SIDE="VarSet.port * VarSet.crank / VarSet.reach"
frame() { # a plate of 8 with a round top, a hole for the shaft, one for the swing pin, and two for the steam
  part 1 Frame
  sketch XZ -8; box -20 0 40 74; formula -1 "VarSet.shaft + VarSet.reach"; leave; pad 8
  sketch XZ -8; round 0 74 40; formula 2 "VarSet.shaft + VarSet.reach"; leave; pad 8   # on its own, because shapes that lie over each other in one sketch come out as nonsense
  sketch XZ 0; round 0 34 6; round 0 74 5; round -3 88.697 2.5; round 3 88.697 2.5
  formula 2 VarSet.shaft; formula 5 "VarSet.shaft + VarSet.reach"; formula 7 "-$SIDE"; formula -5 "$HIGH"; formula -3 "$SIDE"; formula -2 "$HIGH"; leave; carve 8
  ready 1
}
base() { # a board of 100 by 64 and 10 thick, with round corners and a soft edge
  part 2 Base; sketch XY -10; soft -50 -26 100 64 8; leave; pad 10; edge 2 950 520; ready 2
}
soft() { # soft LEFT BOTTOM WIDTH HEIGHT RADIUS: a rectangle with round corners
  at 700 700; key g r; still; key u; still; at 710 690; sleep 0.3; say "$1"; key Tab; say "$2"; key Return; still
  at 1000 200; sleep 0.3; say "$3"; key Tab; say "$4"; key Return; still; at 980 230; sleep 0.3; say "$5"; key Return; still; key Escape; still
}
edge() { click "$2" "$3"; still; click 795 96; still; field 1450 641 "$1"; still; click 1294 335; still; }  # edge 2 950 520: round every edge of the face at that place
crank() { # a disc with a pin in front and the shaft behind. Its own middle is the middle of the shaft. The pin is drawn at the bottom of its way
  part 3 Crank
  sketch XZ 1; round 0 0 26; formula 3 "2 * (VarSet.crank + 5 mm)"; leave; pad 5
  sketch XZ 6; round 0 -8 3.9; formula 2 "-VarSet.crank"; leave; pad 6
  sketch XZ -26; round 0 0 5.9; leave; pad 27; ready 3
}
flywheel() { # a heavy rim, a thin middle with six holes, and a hub on the shaft
  part 4 Flywheel
  sketch XZ -24; round 0 0 72; formula 3 VarSet.wheel; round 0 0 6; leave; pad 10
  sketch XZ -14; round 0 0 58; formula 3 "VarSet.wheel - 14 mm"; round 0 0 16; leave; carve 3
  sketch XZ -24; round 0 0 58; formula 3 "VarSet.wheel - 14 mm"; round 0 0 16; leave; carve 3 back
  sketch XZ -14; round 0 15.5 10; leave; carve 10; again 6 360; ready 4
}
again() { click 113 "$2"; still; click 95 135; still; field 1370 731 "$1"; still; click 1294 335; still; }  # again 6 360: the hole in that row of the list, six times around the shaft
cylinder() { # round in front, flat behind, with its hole from below and the small one for the steam. Its own middle is the pin that it swings on
  part 5 Cylinder
  sketch XY -22; box -8 -8 16 8; leave; pad 44
  sketch XY -22; round 0 -8 16; leave; pad 44
  sketch XY -22; round 0 -8 10; leave; carve 39 back
  sketch XZ 0; round 0 15 2.5; formula 2 VarSet.port; leave; carve 5 back
  sketch XZ -13; round 0 0 4.9; leave; pad 13
  sketch XY 22; round 0 -8 11; leave; pad 2
  sketch XY 24; round 0 -8 6; leave; pad 3; ready 5
}
piston() { # an eye for the crank pin, a rod, and the thick part. Its own middle is the middle of the eye. All of it gets longer or shorter with the numbers
  part 6 Piston
  sketch XZ 6.2; round 0 0 9; round 0 0 4; leave; pad 3.6
  sketch XY 3; round 0 -8 3; leave; pad "=VarSet.reach - VarSet.crank + VarSet.crown - 17 mm"
  sketch XY "=VarSet.reach - VarSet.crank + VarSet.crown - 14 mm"; round 0 -8 9.9; leave; pad 14; ready 6
}
headless() { # not a step of the plan: what happened when the rod was drawn 3.6 thick, exactly as thick as the eye is wide. The last line shows the head, and "OK" takes it away
  begin; part 1 Piston
  sketch XZ 6.2; round 0 0 9; round 0 0 4; leave; pad 3.6
  sketch XY 3; round 0 -8 3.6; leave; pad "=VarSet.reach - VarSet.crank + VarSet.crown - 17 mm"
  sketch XY "=VarSet.reach - VarSet.crank + VarSet.crown - 14 mm"; round 0 -8 9.9; leave
  click 257 96; still; field 1450 504 14; still; click 1535 335; still; key v f; still; shot head-there; click 1294 335; still; shot head-gone
}
nut() { # six sides, 8 from flat to flat
  part 7 Nut; sketch XZ -12.5; at 700 700; key g p 6; still; at 710 690; sleep 0.3; say 0; key Tab; say 0; key Return; still
  at 1000 300; sleep 0.3; say 4.6188; key Tab; say 30; key Return; still; key Escape; still; round 0 0 5; leave; pad 4; ready 7
}
save() { rm -f "$1"; click 600 700; key ctrl+shift+s; till "Save FreeCAD"; key ctrl+a; say "$1"; key Return; gone "Save FreeCAD"; still; }
parts() { begin; frame; base; crank; flywheel; cylinder; piston; nut; save $OUT/parts.FCStd; }

# --- Putting it together, and turning it ---
bench() { click 376 57; still; key Home; say "$1"; [ "$1" != Part ] || key Down; key Return; still; sleep 1; still; }   # bench Assembly: another set of tools. "Part" finds "Part Design" first
ok() { click 1294 375; still; }
row() { /opt/check/bin/python3 /opt/where.py "$1" | cut -d" " -f2; }                       # row Crank001: how far down that name is in the list on the left
pick() { local y; y=$(row "$1"); [ -n "$y" ] || exit 1; click 118 "$y"; still; }
both() { local one two; one=$(row "$1"); two=$(row "$2"); [ -n "$one$two" ] || exit 1; click 118 "$one"; xdotool keydown ctrl; click 118 "$two"; xdotool keyup ctrl; still; }
unfold() { pick "$1"; key Right; still; click 125 $(($(row "$1") + 18)); key Right; still; }   # a part in the list, and then its own middle, with its planes. XY is 90 points lower than the part, XZ 108
foldup() { pick "$1"; key Left; still; click 600 850; still; }
hinge() { # hinge Crank001 875 567: the part turns around the round edge at that place
  unfold "$1"; click 600 850; still; click 452 96; still; click 145 $(($(row "$1") + 108)); still; at "$2" "$3"; still; click "$2" "$3"; still
}
match() { # match 418 108 Crank001 Flywheel001: join the same plane of two parts, the upper one first, with the tool at that place
  unfold "$4"; unfold "$3"; click 600 850; still; click "$1" 96; still
  click 145 $(($(row "$3") + $2)); still; xdotool keydown ctrl; click 145 $(($(row "$4") + $2)); xdotool keyup ctrl; still; ok; foldup "$4"; foldup "$3"
}
together() { # the frame and the base stand still
  local name; bench Assembly; click 600 700; click 27 96; still; click 61 96; still
  for name in Frame Base Crank Flywheel Cylinder Piston Nut; do   # look each up by its name, because the list has another order after the file was opened again
    click 1350 453; key ctrl+a; say $name; still; click 1189 499; still; [ $name != Frame ] || { till "Ground Part"; accept "Ground Part"; still; }
  done; ok
  click 600 850; key v f; still; drag 130 521 130 900; still; pick Base001; click 337 96; still
  hinge Crank001 875 567; ok; foldup Crank001                       # in the hole of the shaft
  match 418 108 Crank001 Flywheel001                                # fixed to each other
  hinge Cylinder001 874 411; ok; foldup Cylinder001                 # on its pin
  match 520 90 Cylinder001 Piston001                                # the piston slides in the cylinder
  hinge Piston001 851 633; field 1300 596 -12; still; ok; foldup Piston001    # and turns on the crank pin, 12 behind the end of it
  match 418 108 Cylinder001 Nut001                                  # the nut is fixed to the cylinder's pin
}
turn() { # one turn in 72 steps, a film of it, and in 24 places a snapshot, which keeps where every part is
  click 1165 907; still; click 1557 488; still; click 1400 609; key ctrl+a; say "initialValue + 2*pi*time"; click 1422 651; still
  field 1430 667 "0.0138888889 s"; still; click 1350 738; still; sleep 2; still
  film "$1"; places; ok
}
film() { rm -f "$OUT/$1.mp4"; click 1567 739; till "Save Animation"; key ctrl+a; say "$OUT/$1.mp4"; key Return; gone "Save Animation"; made $OUT/$1.mp4; still; }
places() { local i
  click 1276 793; for i in $(seq 75); do key Left; done; key Right; still   # its first two pictures are the same
  for i in $(seq 24); do click 222 96; still; key Right Right Right; still; done
}
motion() { together; pick Joints; key space; still; click 600 850; turn turn; save $OUT/engine.FCStd; }

# --- Which parts hit each other? There is no button for it. So this asks for the shape that two parts share, and how large it is ---
share() { click 600 850; both "$1" "$2"; click 1111 96; still; }
weigh() { click 600 850; pick "$1"; click 168 28; still; click 218 124; still; sleep 1; still; click 1462 296; still; shot "$2"; click 1350 296; still; }    # its volume, which stays in the file too
unshare() { click 600 850; pick "$1"; key Delete; till "Delete Intersection"; key Return; gone "Delete Intersection"; }     # take the shared shape away again, and keep the two parts
back() { # back 12: to that snapshot, counted from 0
  local y; pick Snapshots; y=$(row Snapshots); key Right; still; twice 134 $((y + 18 + 18 * $1)); still; sleep 1; still; click 600 850; still; foldup Snapshots
}
change_to() { # change_to wheel 60: one of the numbers of the engine. The panel under the list has to be large for a moment
  local y; case $1 in crank) y=701 ;; crown) y=720 ;; wheel) y=796 ;; esac
  click 600 850; drag 130 875 130 650; still; click 90 159; still; twice 170 $y; still; key ctrl+a; say "$2"; key Return; still; sleep 1; still
  shot "$1-$2"; click 600 850; still; drag 130 651 130 900; still
}
write() { rm -f "$OUT/$1"  # write right.step STEP: all seven parts, each as it was drawn, in a kind of file that other programs read
  click 600 850; click 89 177; xdotool keydown shift; click 83 285; xdotool keyup shift; still; key ctrl+e; till "Export File"
  click 640 651; still; key Home; say "$2"; key Return; still; twice 720 621; key ctrl+a; say "$OUT/$1"; key Return; sleep 1; still
  [ "$2" != STEP ] || { click 878 582; gone "STEP Export"; }; made "$OUT/$1"; still; click 600 850; still
}
clash() {
  bench Part; write parts.step STEP; write parts.obj Alias
  share Base001 Flywheel001; weigh Common wheel-in-base; unshare Common                  # they hit each other all the time
  back 12; share Piston001 Cylinder001; weigh Common piston-at-top; unshare Common       # when the crank is at the top
  back 14; share Piston001 Cylinder001; weigh Common piston-after-30; unshare Common
  back 15; share Piston001 Cylinder001; weigh Common piston-after-45; unshare Common
  save $OUT/clash.FCStd
  # Two numbers put it right. Then the same questions again.
  change_to wheel 60; change_to crown 13; write right.step STEP; write right.obj Alias
  share Base001 Flywheel001; weigh Common wheel-right; unshare Common
  back 12; share Piston001 Cylinder001; weigh Common piston-right; unshare Common; save $OUT/right.FCStd
}

change() { # a longer crank, another turn, and back again
  change_to crank 10; write longer.step STEP; write longer.obj Alias
  bench Assembly; back 0; pick Simulations; key Right; still; twice 130 $(($(row Simulations) + 18)); still; click 1350 738; still; sleep 2; still
  film longer; places; ok; foldup Simulations; shot longer; save $OUT/longer.FCStd
}

fresh() { # fresh right: a new FreeCAD with the same settings, and a file that was saved
  local old; for old in $(pgrep -x freecad); do kill -9 "$old"; done; sleep 2; rm -rf ~/.cache/FreeCAD
  app ~/freecad/AppRun; steady 60; big; steady 20; key ctrl+o; till "Open"; key ctrl+a; say "$OUT/$1.FCStd"; key Return; gone "Open"; sleep 3; still; bench Part; drag 130 523 130 900; still
}
wake() { twice 100 "$(row Assembly)"; still; sleep 1; still; bench Part; }   # the assembly of a file that was opened again. Its snapshots do nothing before this

# --- Is the frame strong enough? ---
alone() { pick Assembly; key space; still; foldup Assembly; pick Frame; key space; still; click 600 850; key 0; still; key v f; still; }   # only the frame, seen from its corner
line() { click "$1" "$2"; key Home shift+End; say "$3"; key Tab; still; }   # type over a number in the tools for strength. Ctrl+A would pick the whole engine there
strength() { # aluminium, held at its lower edge, and 100 newtons against the hole of the swing pin
  fresh right; alone; bench FEM; click 27 96; still
  click 73 96; still; click 1131 797; still; line 1250 562 "70 GPa"; line 1250 593 0.33; click 1294 335; still
  click 705 96; still; key 5; still; key v f; still; click 1230 433; still; click 864 560; still; click 1294 335; still        # seen from below
  click 922 96; still; key 0; still; key v f; still; click 1230 433; still; click 914 398; still; click 1230 433; still          # the inside of the hole
  line 1370 661 "100 N"; click 850 600; still; click 1150 691; still; shot force; click 1294 335; still                          # straight out of the front
  pick Frame; click 1232 96; still; twice 1400 411; line 1400 411 3; click 1464 335; sleep 3; still; click 1238 335; still       # small pieces, of 3 at most
  click 1507 96; still; click 1500 126; still; pick Analysis; key Right; still; pick SolverCalculiX; click 393 27; still; click 427 214; sleep 10; still
  pick FEMMeshNetgen; key space; still; pick SolverCalculiXResult; click 221 135; still
  click 1376 639; still; click 1280 661; still; line 1330 490 0.08; click 1238 335; still; click 600 860; still                 # its colours, and its bend 80 times as large. The program wants 0.08 for that
  shot strength; save $OUT/strength.FCStd
}

# --- The drawing for the workshop. On the screen a millimetre of the paper is 3.84 points ---
measure() { # measure 830 670 782 580: the tool, one or two edges or corners of the drawing, and where the number goes
  click 500 760; still; click 567 96; still
  while [ $# -gt 2 ]; do click "$1" "$2"; still; shift 2; done
  at $(($1 + 5)) $(($2 + 5)); sleep 0.3; click "$1" "$2"; still; key Escape; still
}
write_in() { twice "$1" "$2"; till "Change Editable Field"; key ctrl+a; say "$3"; key Return; gone "Change Editable Field"; }   # one of the texts at the bottom of the sheet
drawing() {
  fresh right; alone; bench TechDraw; key 1; still; key v f; still
  click 61 96; till "Select a template"; say ISO/A4_Landscape_ISO5457_minimal.svg; key Return; gone "Select a template"; sleep 1; still
  pick Frame; click 210 96; still; sleep 1; still; click 1320 628; still; click 1293 295; still; click 500 850; key v f; still   # from the front, and next to it from the side
  click 926 500; still; drag 869 311 850 240; still; click 500 760; still                                  # up, away from the texts
  click 907 560; still; click 107 956; still; drag 130 875 130 560; still; click 110 734; still; drag 130 561 130 885; still; click 146 956; still    # show the middles of the holes. Without this it measures from their edges
  measure 890 630 907 670; measure 1050 630 1056 670; measure 1050 270 1050 630 1095 470                    # 40 wide, 8 thick, 94 high
  measure 907 500 830 630 782 580; measure 907 346 830 630 759 540; measure 896 288 830 630 710 470         # how high the holes are
  measure 896 288 919 288 907 225; measure 895 500 950 540; measure 898 341 950 380; measure 892 284 800 235; measure 961 292 995 250
  shot measures
  write_in 890 730 Aluminium; write_in 789 775 "Steam engine: frame"; write_in 1120 775 openclone; write_in 1114 822 "-"; write_in 781 868 1; write_in 1341 866 A
  rm -f $OUT/frame.pdf; click 293 27; still; click 300 49; still; click 580 220; till "Export Page"; key ctrl+a; say $OUT/frame.pdf; key Return; gone "Export Page"; made $OUT/frame.pdf; still
  shot drawing; save $OUT/drawing.FCStd
}

# --- The instructions for a milling machine ---
speed() { # speed 476 "6 mm drill" 100 100 3000: the tool in that row of the list gets this name, moves so many millimetres a minute sideways and down, and turns so often
  click 1240 "$1"; still; click 1209 855; till "Tool Controller Editor"; click 752 209; key ctrl+a; say "$2"; line 832 318 "$3 mm/min"; line 832 349 "$4 mm/min"; line 584 602 "$5"; click 893 806; gone "Tool Controller Editor"
}
wide() { click 125 "$1"; still; key Right; still; key Down; still; twice 170 "$2"; still; key ctrl+a; say "$3 mm"; key Return; still; }   # wide 482 889 6: how wide the tool in that row is. The panel under the list has to be large
operation() { # operation 508 1: that line of the menu, with that tool, counted from 0. By itself it takes the tool of the step before
  click 600 860; still; click 278 27; still; click 304 "$1"; sleep 3; windows | grep -q "Tool Controller Selection" && { click 797 486; gone "Tool Controller Selection"; }; sleep 1; still
  click "$3" 374; still; click 1400 426; still; key Home; local i; for i in $(seq "$2"); do key Down; done; key Return; still; shot "tool-$2"
}
depth() { # depth 571 "OpFinalDepth - (0.5 mm)": the formula of the depth at that place
  click 1527 "$1"; till "Expression Editor"; key ctrl+a; say "$2"; still; agree; still
}
drill() { # drill 2 505: find the holes for that drill, and take the ones in these rows out again, because it also finds every larger hole
  operation 508 "$1" 1223; click 1384 374; still; click 1504 641; still; click 1491 664; still       # deeper by the length of its tip
  click 1130 374; still; click 1234 700; still; sleep 1; still; shot "holes-$1"; local y; for y in "${@:2}"; do click 1174 "$y"; still; done; shot "drill-$1"
  click 1310 374; still; depth 571 "OpFinalDepth - (0.5 mm)"; click 1238 295; still
}
outline() { operation 365 0 1205; click 1168 374; still; depth 571 "(2 mm)"; depth 611 "OpFinalDepth - (0.5 mm)"; shot outline; click 1238 295; still; }   # once around with the cutter, 2 deeper each time
mill() {
  fresh right; alone; bench CAM; pick Frame; click 27 96; till "New Job"; click 924 744; still; click 900 825; still; click 922 786; gone "New Job"; sleep 1; still    # millimetres a minute
  click 870 700; still; click 1481 801; still; sleep 1; still                                            # lay it on its back
  local y; for y in 505 536; do line 1260 $y 10; line 1430 $y 10; done; line 1260 567 0; line 1430 567 0; click 1500 466; still; key 0; still; key v f; still   # a plate that is 10 larger on each side
  click 1361 365; still; click 1349 855; till "Toolbit Selector"; click 600 280; still; for y in 1 2 3; do click 598 741; still; done; click 1128 741; gone "Toolbit Selector"; still
  speed 476 "6 mm drill" 100 100 3000; speed 506 "5 mm drill" 100 100 3000; speed 536 "2.5 mm drill" 100 100 5000; speed 566 "6 mm cutter" 300 100 6000; shot tools; click 1293 295; still
  pick Job; key Right; still; click 97 428; still; key Right; still; drag 130 875 130 650; still
  wide 446 908 6; wide 482 889 6; wide 536 889 2.5; drag 130 651 130 885; still; click 97 428; key Left; still                                      # every drill in the box is 5 wide
  drill 1; drill 2 505; drill 3 535 565; outline; shot job
  rm -f $OUT/*.nc; pick Job; click 278 27; still; click 304 122; till "Post Processor"; click 700 348; say linuxcnc; sleep 1; shot machines; click 795 566; till "CAM Export Gcode"; click 694 567; gone "CAM Export Gcode"; made $OUT/right.nc
  save $OUT/mill.FCStd; simulate
}
simulate() { # watch it being cut, and take a picture of it again and again
  click 600 860; pick Job; click 278 27; still; click 304 195; sleep 4; still; click 1560 405; sleep 5; click 379 916; sleep 0.5; click 286 916
  local i; for i in $(seq -w 120); do shot "cut-$i"; sleep 0.2; done      # with 80, the last round wasn't finished
}

# --- The picture for the customer ---
picture() {
  local old; for old in $(pgrep -x freecad); do kill -9 "$old"; done; . /opt/freecad-blender.sh
  start; parts_in_place; studio; save engine
  put 1012 924 19; rm -f $OUT/turned.obj; op "export wavefront"; file work/out turned.obj; made $OUT/turned.obj       # a quarter of a turn, to measure
  film still 14 14 1600 1200; film turn 1 72 1000 750
}

# --- The first job of the article, as a reader does it: a FreeCAD that was never used, and the file from the page ---
first() { # first ~/work/in/engine.FCStd
  local old n; for old in $(pgrep -x freecad); do kill -9 "$old"; done; sleep 2; rm -rf ~/.config/FreeCAD ~/.local/share/FreeCAD ~/.cache/FreeCAD
  app ~/freecad/AppRun; steady 60; big; steady 20; click 1446 726; steady 20; key ctrl+o; till Open; key ctrl+a; say "$1"; key Return; gone Open; sleep 3; still
  click 90 197; still; shot first-numbers; twice 135 592; still; key ctrl+a; say 10; key Return; still; sleep 1; still          # the crank
  twice 98 341; still; sleep 2; still; click 117 355; still; key Right; still; twice 135 374; still; sleep 1; still; shot first-open
  click 1346 738; sleep 2; still; click 1417 866; for n in 1 2 3 4 5 6; do sleep 0.6; shot "first-$n"; done
  click 1294 375; still; click 90 158; still; twice 135 666; still; key ctrl+a; say 72; key Return; still; sleep 1; still; shot first-broken       # the wheel, into the wood
}
