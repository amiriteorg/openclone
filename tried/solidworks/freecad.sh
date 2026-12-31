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
field() { # type over a number. One that begins with "=" is a formula, and a window opens for it, sometimes with its button below the screen
  click "$1" "$2"; key ctrl+a; say "$3"; [[ $3 == =* ]] || { key Tab; return; }
  till "Expression Editor"; wmctrl -r "Expression Editor" -e 0,400,300,-1,-1; sleep 0.5; still; click 697 487; gone "Expression Editor"
}

begin() { # a FreeCAD that has never been used, with an empty file and the six numbers of the engine
  local old; for old in $(pgrep -x freecad); do kill "$old"; done; sleep 2
  rm -rf ~/.config/FreeCAD ~/.local/share/FreeCAD ~/.cache/FreeCAD
  app ~/freecad/AppRun; steady 60; big; steady 20
  click 1164 590; steady 20; click 1446 726; steady 20; key ctrl+n; steady 20   # the dark look
  key ctrl+comma; till Preferences 120; click 411 639; steady 10; click 1113 626; sleep 0.5; key End Return; steady 5; click 1013 892; gone Preferences  # type positions too while drawing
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
  if [ "$1" -gt 0 ]; then twice 1240 $((458 + 26 * $1)); else click 1340 484; key End; sleep 0.5; twice 1240 $((666 + 26 * $1)); fi; till Insert; key ctrl+a; say "=$2"; sleep 1; still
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
nut() { # six sides, 8 from flat to flat
  part 7 Nut; sketch XZ -12.5; at 700 700; key g p 6; still; at 710 690; sleep 0.3; say 0; key Tab; say 0; key Return; still
  at 1000 300; sleep 0.3; say 4.6188; key Tab; say 30; key Return; still; key Escape; still; round 0 0 5; leave; pad 4; ready 7
}
save() { click 600 700; key ctrl+shift+s; till "Save FreeCAD"; key ctrl+a; say "$1"; key Return; gone "Save FreeCAD"; still; }
parts() { begin; frame; base; crank; flywheel; cylinder; piston; nut; save $OUT/parts.FCStd; }
