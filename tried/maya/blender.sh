# The ten jobs in Blender 5.3.1. The points are screen points on a desk of 1600 by 1000, docs/trying.md explains it.
# Run "start" before each job. Every job leaves its scene in ~/work, and the last one puts them together.

start() { # a fresh start, as if for the first time, with nothing in the scene, or with a scene that was saved: start robot
  local old; for old in $(pgrep -x blender); do kill "$old"; done; sleep 1; rm -rf ~/.config/blender; INSTANCED=""
  # OpenGL, because the stand-in for a graphics card that these machines have made Blender crash with Vulkan, which it takes otherwise.
  app ~/blender/blender --gpu-backend opengl --window-geometry 0 0 1600 1000; sleep 5; big; steady 20
  click 800 708; sleep 1; at 640 860; key Escape; sleep 0.5       # the first welcome asks for the language, the second closes by itself
  if [ -n "${1:-}" ]; then load "$1"; else at 640 600; key a; key Delete; steady 10; fi
}
still() { # wait until the screen stands still and Blender waits for the next hand movement. "steady" also waits for its other work
  local a b i one two main quiet=0; main=$(pgrep -xo blender); main=/proc/$main/task/$main
  a=$(import -window root rgb:- | md5sum); one=$(awk '{ print $14 + $15 }' "$main/stat")
  for i in $(seq 900); do
    sleep 0.08; b=$(import -window root rgb:- | md5sum); two=$(awk '{ print $14 + $15 }' "$main/stat") # what its window did until now, in hundredths of a second
    if [ "$a" != "$b" ] || [ $((two - one)) -gt 2 ] || [[ $(cat "$main/wchan") == futex* ]]; then quiet=0 # futex: it waits for its own other threads
    else quiet=$((quiet + 1)); [ $quiet -lt 2 ] || return 0; fi
    a=$b; one=$two
  done
}
# Blender keeps every key and click in a queue and loses none, so these don't have to be as slow as those in hand.sh.
key() { xdotool key --clearmodifiers --delay 25 "$@"; sleep 0.08; }
say() { xdotool type --clearmodifiers --delay 8 -- "$1"; sleep 0.08; }
click() { at "$1" "$2"; xdotool click "${3:-1}"; sleep 0.12; }
twice() { at "$1" "$2"; xdotool click --repeat 2 --delay 80 1; sleep 0.12; }
at() { xdotool mousemove "$1" "$2"; sleep 0.06; }
op() { at "${2:-640}" "${3:-600}"; key F3; still; say "$1"; still; key Return; still; }  # look a command up by its name and use it
put() { # type over the number or the name at a place, and go on to the next ones with the tab key. "." leaves one as it is
  local x=$1 y=$2; shift 2; into "$x" "$y" || { echo "The field at $x $y doesn't open."; exit 1; }
  fill "$@"
}
fill() { # the same for a field that is open already
  while [ $# -gt 0 ]; do
    [ "$1" = . ] || { key ctrl+a BackSpace; say "$1"; }
    shift; [ $# = 0 ] || key Tab
  done
  key Return; still
}
into() { # click twice on a field, until it can be typed in. Then it gets darker. Typing next to a field would be a lot of commands
  local before i try; at "$1" "$2"; at $(($1 + 1)) "$2"; still          # the second small move, because a field first lights up under the hand
  for try in 1 2 3 4; do
    before=$(field "$1" "$2"); xdotool click --repeat 2 --delay 80 1
    for i in $(seq 15); do sleep 0.08; [ "$(field "$1" "$2")" = "$before" ] || { sleep 0.08; return 0; }; done
  done
  return 1
}
field() { import -window root -crop "24x10+$(($1 - 12))+$(($2 - 5))" rgb:- | md5sum; }
name() { at 640 600; key F2; still; key ctrl+a; say "$1"; key Return; still; }
place() { click 1332 515; still; put 1493 362 "$@"; }             # where it is, how it is turned, and how large: x y z, x y z, x y z
colour() { # open the colour at that place, type its number, and close it with a click next to it
  local x=$(($1 - 51)) y=$(($2 - 30)) closed try
  for try in 1 2 3; do at "$1" "$2"; still; closed=$(field $x $y); click "$1" "$2"; still; [ "$(field $x $y)" = "$closed" ] || break; done
  put $x $y "$3"; click 1340 940; still; at 640 850; still
}
modifier() { click 1332 543; still; click 1470 300; still; say "$1"; still; key Return; still; }
material() { # material mint 5fc9a0 0 0.35: a new one, with its colour, how metallic and how rough it is
  click 1332 683; still; click 1476 384; still; put 1424 384 "$1"; colour 1513 510 "$2"; put 1513 534 "$3" "$4"
}
shine() { click 1366 804; still; colour 1503 835 "$1"; put 1503 860 "$2"; click 1366 804; still; }   # shine d9fff0 2: the material that is open gives light
wear() { click 1332 683; still; click 1366 384; still; say "$1"; still; key Return; still; }    # take one that is there already
part() { # part head cube mint 0 0 1.7  0 0 0  .3 .2 .2: a shape with its name, its material, where it is, how it is turned, and half its size
  op "add $2"; name "$1"; place "${@:4}"; at 640 600; key ctrl+a; still; key s; still; wear "$3"
}
pick() { put 1480 57 "$1"; click 1415 $((123 + 20 * ${2:-0})); still; }             # take an object from the list at the top right, by its name
# The settings of a modifier. The first number says how many closed ones are above it, because each of those takes 27 points.
fold() { click 1366 $((332 + 27 * $1)); still; }
round() { modifier bevel; put 1503 $((409 + 27 * $1)) "$2" "$3"; fold "$1"; }                       # round 0 0.07 6: how far, and in how many steps
row() { modifier array; put 1493 $((393 + 27 * $1)) "$2"; click 1493 $((418 + 27 * $1)); still; put 1493 $((443 + 27 * $1)) "${@:3}"; fold "$1"; }  # row 0 5 0.1 0 0: five of them, and the way from one to the next
carve() { modifier boolean; click 1497 $((412 + 27 * $1)); still; say "$2"; still; key Return; still; fold "$1"; }  # carve 1 holes: take the shape of another object away
twin() { modifier mirror; [ "$2" != xy ] || click 1504 $((363 + 27 * $1)); still; fold "$1"; }      # twin 0 x: the same on the other side, or on all four with xy
free() { at 640 600; key ctrl+a; still; key a; still; }            # make the middle of the world its own middle, for rows and twins
smooth() { op "shade auto smooth"; }
ring() { # ring neck rubber 0 0 1.4 .1 .02 90: its name, material and place, how large, how thick, and turned upright or not
  op "add torus"; at 640 600; key F9; still; put 850 754 "$6" "$7" "$3" "$4" "$5" "${8:-0}" 0 0; key Escape; still; name "$1"; op "shade smooth"; wear "$2"
}
sign() { # click on a small sign at the end of a line in that list, until it looks different. A click that got lost once left what cuts the holes in the robot
  local before try; at 640 500; still; before=$(field "$1" "$2")
  for try in 1 2 3; do click "$1" "$2"; at 640 500; still; [ "$(field "$1" "$2")" = "$before" ] || return 0; done
  echo "The sign at $1 $2 doesn't change."; exit 1
}
hidden() { pick "$1"; sign 1579 123; sign 1558 123; put 1480 57 ""; }                       # a cutter isn't seen in pictures and not on the screen

file() { # answer Blender's file window, which opens a little lower each time: the folder, the name, and the button. file work robot.blend
  local i X Y WIDTH HEIGHT WINDOW SCREEN
  for i in $(seq 100); do [ "$(xdotool getactivewindow getwindowname)" != "Blender File View" ] || break; sleep 0.2; done
  sleep 1; still; eval "$(xdotool getactivewindow getwindowgeometry --shell)"
  put $((X + 552)) $((Y + 4)) "/home/person/$1/"; sleep 1; still       # it reads the folder, and a key that comes too early would be meant for the files in it
  put $((X + 488)) $((Y + 560)) "$2"; click $((X + 982)) $((Y + 560)); sleep 0.5; steady "${3:-60}"
}
save() { # save fox. After painting it asks first whether to save the painted picture too: save fox painted
  rm -f ~/work/"$1.blend"; at 640 500; key ctrl+shift+s; [ -z "${2:-}" ] || { sleep 1; still; click 955 543; }
  file work "$1.blend"; made ~/work/"$1.blend"
}
load() { [ -s ~/work/"$1.blend" ] || { echo "There is no $1."; exit 1; }; at 640 500; key ctrl+o; sleep 1.5; still
  [ "$(opened | wc -l)" -gt 1 ] || click 698 538                      # it asks whether to save what is open. No
  file work "$1.blend"
}

# Light, camera and pictures
aim() { # aim 3 -4 2 0 0 1: how something at the first place is turned when it looks at the second one
  python3 -c "import math,sys; a=[float(v) for v in sys.argv[1:]]; x,y,z=(a[3]-a[0],a[4]-a[1],a[5]-a[2]); print(f'{math.degrees(math.acos(-z/math.hypot(x,y,z))):.2f} 0 {math.degrees(math.atan2(-x,y)):.2f}')" "$@"
}
lamp() { # lamp key -3 -3 4  0 0 1  2 400 ffe0c0: its name, where it is, where it shines, its size, its power and its colour
  op "add area light"; name "$1"; place "${@:2:3}" $(aim "${@:2:6}"); click 1332 598; still; put 1503 574 "$8"; put 1503 472 "$9"; colour 1503 436 "${10}"
}
eye() { # eye 3 -6 2  0 0 1  50 2.8 6: where the camera is, where it looks, its lens in millimetres, and if not all is to be sharp, the aperture and the distance
  op "add camera"; name camera; place "${@:1:3}" $(aim "${@:1:6}"); click 1332 598; still; put 1503 394 "$7"
  [ $# -lt 9 ] || { click 1380 661; still; put 1503 713 "$9"; put 1503 774 "$8"; }
}
forest() { # the light of a real forest, from a picture that goes all the way around. forest 16 after "cycles", which moves these settings down a little
  local m=${1:-0}; click 1332 443; still; click 1457 $((409 + m)); still; click 1046 $((498 + m)); still; click 1542 $((434 + m)); still; file work/in forest_slope_2k.hdr
}
sun() { # sun 6 ffe0b0 50 0 40: how strong, its colour, and how it is turned
  op "add sun"; name sun; place 0 0 20 "${@:3}"; click 1332 598; still; colour 1503 436 "$2"; put 1503 472 "$1"; put 1503 552 3
}
look() { pick camera; place "${@:1:3}" $(aim "${@:1:6}"); click 1332 598; still; put 1503 394 "$7"; }   # the same as "eye", for the camera that is there already
sky() { click 1332 443; still; colour 1507 425 "$1"; put 1507 450 "$2"; }                            # sky 101820 0.5: the light that comes from everywhere
cycles() { click 1332 302; still; click 1529 299; still; key c; still; put 1513 568 "$1" "$2"; }     # before the light and the camera, because it changes their settings. cycles 0.02 256: how much grain is left, and how often it looks at most
film() { # film build 1 1 1500 1000: from which picture to which, and how large
  local end; end=$(printf %04d "$3"); mkdir -p ~/work/out/"$1"; rm -f ~/work/out/"$1"/0*.png
  click 1332 331; still; high; put 1517 325 "$4" "$5"; put 1517 544 "$2" "$3"; put 1465 699 "/home/person/work/out/$1/"
  at 640 500; key ctrl+F12; sleep 5; [ "$(opened | wc -l)" -gt 1 ] || { echo "It doesn't start the pictures."; exit 1; }
  until [ -s ~/work/out/"$1/$end.png" ]; do sleep 1; done; sleep 2; still; key Escape; sleep 1; still # the pictures have a window of their own
}
floor() { # floor 25: turned as far as the camera is, so that its far end is level in the picture
  op "add plane"; name floor; place 0 0 0  0 0 ${1:-0}  200 200 200; material floor 0c1110 0 0.32
}
measure() { /opt/check/bin/python3 /opt/check.py "$1"; }             # with other software, which reads what was saved
lights() { # three lights in a dark room
  sky 1a2422 0.35
  lamp key -3.2 -4 4.2  0 0 1  2.4 420 fff0dc; lamp side 4 -1.5 2.2  0 0 1  1.6 260 bfe8ff; lamp back 1.5 3.4 5.4  0 0 1.2  2.5 620 c4f5de
}

tin() { # the robot, which most of the other jobs need
  local m side s
  op "add cube"; name start
  for m in "mint 4fb892 0 0.28" "steel c3c6ca 1 0.27" "rubber 141416 0 0.55" "red c8371f 0 0.3" "brass d8a550 1 0.25" "black 050505 0 0.2" "white f2efe6 0 0.4"; do
    material $m; click 1532 384; still
  done
  material glow d9fff0 0 0.3; shine d9fff0 1.2
  at 640 600; key Delete; still
  # The body, with two rows of holes that go all the way through. What only cuts begins with "a", so that it is the first in the list.
  part body cube mint 0 0 1.02  0 0 0  .35 .23 .36; smooth; round 0 0.07 6
  part a-holes cylinder mint -.2 0 .74  90 0 0  .034 .034 .5; free; row 0 5 .1 0 0; row 1 2 0 0 .1
  pick body; carve 1 a-holes; round 2 0.008 3
  part body-belt cube steel 0 0 .93  0 0 0  .362 .242 .022; smooth; round 0 0.012 3
  part body-rivets uvsphere steel .265 -.229 .72  0 0 0  .015 .012 .015; op "shade smooth"; free; row 0 6 0 0 .112; twin 1 xy
  part body-side-rivets uvsphere steel .349 -.14 .72  0 0 0  .012 .015 .015; op "shade smooth"; free; row 0 6 0 0 .112; twin 1 xy
  # On its chest a gauge and two lamps, on its back the key to wind it up.
  part body-gauge cylinder steel -.13 -.24 1.18  90 0 0  .115 .115 .025; smooth; round 0 0.012 3
  part body-gauge-face cylinder white -.13 -.262 1.18  90 0 0  .092 .092 .006
  part body-gauge-hand cube red -.11 -.27 1.2  0 40 0  .006 .003 .05
  part body-gauge-hub cylinder black -.13 -.27 1.18  90 0 0  .014 .014 .006
  part body-lamp-1 uvsphere red .06 -.235 1.23  0 0 0  .036 .025 .036; op "shade smooth"
  part body-lamp-2 uvsphere glow .16 -.235 1.23  0 0 0  .036 .025 .036; op "shade smooth"
  part body-knob cylinder brass .11 -.245 1.11  90 0 0  .04 .04 .022; smooth; round 0 0.008 3
  part key-shaft cylinder brass 0 .29 1.05  90 0 0  .02 .02 .1; smooth
  for s in -.08 .08; do ring key-ring$s brass $s .38 1.05 .07 .02 90; done
  # Neck and head
  ring neck rubber 0 0 1.37 .1 .026; row 0 3 0 0 .04
  part head cube mint 0 0 1.71  0 0 0  .3 .23 .22; smooth; round 0 0.07 6
  part a-mouth cube mint 0 -.23 1.59  0 0 0  .13 .05 .032; round 0 .03 5
  pick head; carve 1 a-mouth; round 2 0.006 3
  part head-mouth cube black 0 -.186 1.59  0 0 0  .125 .004 .03
  part head-tooth cylinder steel -.1 -.2 1.59  0 0 0  .008 .008 .036; smooth; free; row 0 6 .04 0 0
  for s in -.125 .125; do
    ring head-eye-ring$s steel $s -.228 1.75 .085 .022 90
    part head-eye$s uvsphere glow $s -.222 1.75  0 0 0  .082 .03 .082; op "shade smooth"
    part head-pupil$s uvsphere black ${s/25/16} -.246 1.745  0 0 0  .03 .012 .03; op "shade smooth"
  done
  part head-cap cylinder steel 0 0 1.935  0 0 0  .09 .09 .018; smooth; round 0 0.012 3
  part head-aerial cylinder steel 0 0 2.04  0 0 0  .009 .009 .1; smooth
  part head-ball uvsphere red 0 0 2.16  0 0 0  .034 .034 .034; op "shade smooth"
  # What it has twice: ears, arms, legs
  for s in - ""; do
    side=$([ -z "$s" ] && echo L || echo R)
    part head-ear.$side cylinder steel ${s}.32 0 1.72  0 90 0  .075 .075 .035; smooth; round 0 0.014 3
    part head-ear-pin.$side cylinder brass ${s}.36 0 1.72  0 90 0  .03 .03 .03; smooth; round 0 0.008 3
    part body-shoulder.$side uvsphere steel ${s}.4 0 1.24  0 0 0  .09 .09 .09; op "shade smooth"
    ring arm.$side rubber ${s}.47 0 .76 .046 .021; row 0 13 0 0 .036
    part hand-cuff.$side cylinder steel ${s}.47 0 .71  0 0 0  .068 .068 .042; smooth; round 0 0.014 3
    ring hand.$side steel ${s}.47 0 .6 .078 .026 90
    part a-grip.$side cube steel ${s}.47 0 .52  0 0 0  .036 .06 .07
    pick hand.$side; carve 0 a-grip.$side; round 1 0.006 3
    part body-hip.$side cylinder steel ${s}.18 0 .655  0 0 0  .085 .085 .03; smooth; round 0 0.012 3
    ring leg.$side rubber ${s}.18 0 .2 .06 .025; row 0 11 0 0 .042
    part foot-cuff.$side cylinder steel ${s}.18 0 .18  0 0 0  .078 .078 .025; smooth; round 0 0.01 3
    part foot.$side cube steel ${s}.19 -.05 .085  0 0 0  .145 .24 .085; smooth; round 0 0.05 5
  done
  for s in holes mouth grip.L grip.R; do hidden a-$s; done
  # One number for the big round edges: the head and the feet take theirs from the body.
  pick body; rounding n; for s in head foot.L foot.R; do pick $s; rounding p; done
  put 1480 57 ""; save robot
}
build() {
  tin; export_obj build robot; pick body; click 1332 543; still; click 1366 332; still; seen 1; key Home; still; shot build
  cycles 0.03 128; floor; lights; eye 2.6 -5.6 1.7  0 0 1.08  62; film build 1 1 1500 1000
  pick body; click 1332 543; still; put 1503 409 0.02; film build-sharper 1 1 1500 1000                                # the same number with the edges almost sharp
  pick floor; at 640 500; key Delete; still; export_obj build robot-sharper
  measure build
}
rounding() { click 1332 543; still; click 1366 332; still; click 1503 409 3; still; key "$1"; still; click 1366 332; still; }   # the right button on how round it is, then "copy as New driver" or "Paste driver"
export_obj() { mkdir -p ~/work/out/"$1"; rm -f ~/work/out/"$1/$2.obj"; op "export wavefront"; file "work/out/$1" "$2.obj"; made ~/work/out/"$1/$2.obj"; }

export_usd() { # export_usd plants path: the whole scene, with each plant only as a place, a turn and a size
  mkdir -p ~/work/out/"$1"; rm -f ~/work/out/"$1/$2.usda"; op "export usd"; sleep 1; still; eval "$(xdotool getactivewindow getwindowgeometry --shell)"
  if [ -z "${INSTANCED:-}" ]; then                                    # Blender keeps this setting until it is closed. Without it, it writes every leaf of every plant, and runs out of memory
    local low_right="$((X + 980)) $((Y + 400))"; at $low_right; xdotool click --repeat 60 --delay 20 5; still; click $((X + 846)) $((Y + 523)); still; at $low_right; xdotool click --repeat 60 --delay 20 5; still
    click $((X + 928)) $((Y + 521)); still; INSTANCED=yes
  fi
  file "work/out/$1" "$2.usda" 200; made ~/work/out/"$1/$2.usda"
}

brush() { at 640 500; key "$1"; still; put 212 87 "$2" "$3"; at 640 500; }  # brush g 300 0.5: the key of a brush, how large it is, and how strong
blob() { at 640 500; click 25 870; still; put 212 87 "$1" "$2"; at 640 500; }  # this brush has no key, it is the first in the row
stroke() { # stroke "x y pressure" "x y pressure" …: draw with the pen from one point to the next
  python3 - "$@" <<'END' | pen
import sys
points = [[float(number) for number in point.split()] for point in sys.argv[1:]]
for one, two in zip(points, points[1:]):
    steps = max(2, int(max(abs(two[0] - one[0]), abs(two[1] - one[1])) / 6))
    for step in range(steps):
        print(*(a + (b - a) * step / steps for a, b in zip(one, two)))
print(*points[-1])
print()
END
  still
}
seen() { at 640 500; key "KP_$1"; still; }                          # seen from the front 1, from its left side 3, from above 7
melt() { click 1200 87; still; put 1250 125 "$1"; click 1200 240; still; at 700 860; at 640 500; click 25 870; at 640 500; steady 60; }   # melt 0.03: make the skin new, with faces of one size, so that what was pulled out has enough of them

ball() {
  op "add ico sphere"; at 640 600; key F9; still; put 851 650 6; key Escape; still; name toad
  click 103 57; still; click 90 127; still; click 1003 87; still    # to the sculpting, and the same on both sides
  seen 3; key Home; still; key KP_Subtract; still; key KP_Subtract; still
}
toad() {
  # The body: the head to the front, the back end down, a flat belly, and wider than it is high.
  seen 3; brush g 520 1; stroke "480 440 1" "385 400 1"; stroke "850 540 1" "970 610 1"; stroke "655 690 1" "655 640 1"
  stroke "760 300 1" "790 370 1"
  seen 1; brush g 480 1; stroke "830 560 1" "920 600 1"
  melt 0.03
  # Back legs: thick thighs, and long feet that lie on the ground.
  seen 3; blob 300 1; stroke "830 560 1" "800 570 1" "780 580 1" "800 560 1" "840 550 1" "800 570 1" "780 560 1" "820 560 1"
  brush k 200 1; stroke "790 640 1" "760 680 1" "560 690 1"
  # Front legs
  seen 1; brush k 230 1; stroke "790 580 1" "870 640 1" "850 700 1"
  melt 0.025
  brush i 110 1; stroke "850 640 1" "850 690 1" "850 640 1" "850 690 1"
  seen 3; stroke "740 680 1" "570 690 1" "740 680 1" "570 690 1"
  melt 0.025
}
again() { local i; for i in $(seq "$1"); do stroke "${@:2}"; done; }  # again 5 "x y pressure" …: the same stroke five times
eyes() {
  # Bumps for the eyes, and feet that point to the front
  seen 7; blob 170 1; again 4 "762 640 1" "764 644 1"; seen 1; blob 120 1; again 3 "770 305 1" "772 301 1"
  seen 3; brush g 120 1; stroke "405 655 1" "360 672 1"; brush i 80 1; again 2 "400 670 1" "365 675 1"
  melt 0.007
}
round_about() { # round_about x y r pressure: the points of a circle, for stroke
  python3 -c "import math,sys; x,y,r,p=map(float,sys.argv[1:]); print(*(f'{x+r*math.cos(a/12*math.pi):.0f},{y+r*math.sin(a/12*math.pi):.0f},{p}' for a in range(26)))" "$@"
}
circle() { local points; read -ra points <<< "$(round_about "$@")"; stroke "${points[@]//,/ }"; }
dots() { # dots "x y pressure" …: touch the skin once at each place
  local dot; for dot in "$@"; do echo "$dot"; echo "$dot"; echo; done | pen; still
}
crease() { at 640 500; click 285 870; still; put 212 87 "$1" "$2"; at 640 500; }
face() {
  seen 1; crease 48 1; again 3 "655 440 0.7" "760 432 0.8" "830 405 0.8" "865 370 0.5"
  # Round eyes with a lid around them, and two nostrils
  seen 3; brush i 110 0.6; again 4 "452 272 1" "454 274 1"; brush s 130 0.8; again 3 "440 262 1" "460 280 1"
  crease 24 0.8; circle 472 298 31 1; circle 472 298 31 1; brush i 50 0.5; again 3 "472 298 1" "474 299 1"
  seen 1; crease 22 1; again 2 "682 385 1" "690 380 1"
  # Toes: grooves between them, on the front feet and on the back feet
  crease 26 1; again 2 "842 668 .7" "838 715 1"; again 2 "866 668 .7" "870 715 1"
  seen 3; again 2 "600 672 .5" "556 676 1"; again 2 "610 690 .5" "560 698 1"
  brush s 70 1; again 3 "690 618 1" "650 632 1"; seen 7; brush s 120 1; again 2 "655 180 1" "740 215 1"
}
warts() {
  seen 7; blob 54 1; dots "700 520 1" "755 470 .8" "690 430 .9" "790 540 .9" "735 390 .7" "830 480 1" "680 340 .6" "800 420 .8" "720 580 .7" "850 560 .7" "780 340 .8" "700 270 .6" "860 420 .6" "745 300 .7"
  blob 30 1; dots "672 480 1" "725 505 1" "720 440 1" "775 505 1" "765 425 1" "810 510 1" "775 385 1" "705 380 1" "840 440 1" "815 370 1" "740 345 1" "675 300 1" "725 260 1" "800 300 1" "690 560 1" "760 570 1"
  seen 3; blob 40 1; dots "620 430 1" "680 455 1" "590 480 .8" "650 500 .7" "720 440 .9" "740 490 .7" "850 520 .8" "800 500 .9" "820 570 .7" "880 580 .8" "760 550 .6" "540 500 .6"
  blob 24 1; dots "600 455 1" "650 460 1" "625 485 1" "685 490 1" "705 470 1" "560 470 1" "780 530 1" "840 545 1" "865 550 1" "800 545 1" "835 600 1" "790 590 1"
}
paint() { click $((30 + 57 * $1)) 880; still; click 170 83; still; put 250 403 "$2"; click 1340 960; still; put 434 83 "$3" "$4"; at 640 500; }  # paint 5 a39a63 300 0.4: which brush in the row, its colour, how large and how strong it is
sculpt() {
  ball
  brush v 90 0.5; stroke "560 380 0.3" "560 580 0.3"; stroke "740 380 1" "740 580 1"; object; export_obj sculpt press   # two strokes, the second one three times as hard, to measure
  at 640 500; key ctrl+z; still; click 103 57; still; click 90 127; still; at 640 500; key ctrl+z; still; key ctrl+z; still
  toad; eyes; face; warts
  object; place 0 0 1.07; op "shade smooth"; export_obj sculpt toad; seen 3; key Home; still; shot sculpt
  material clay 6d706c 0 0.5; cycles 0.02 256; floor; lights; eye 6.8 -1.9 2.9  0 0.1 0.95  58; film sculpt-clay 1 1 1500 1000
  pick toad; tiles 0.8; click 1332 683; still; click 1580 318; still; material stone 8a8a80 0 0.85; image mossy_rock_diff_1k.jpg       # out of mossy stone
  look 5.2 -5.4 2.9  0.05 0.25 0.88  60; film sculpt 1 1 1500 1000; save toad
  measure sculpt
}
object() { click 103 57; still; click 90 84; still; }                # back to whole objects

fluid() { click 1332 599; still; click 1470 409; still; click 1505 $((516 + 27 * ${2:-0})); still; key "$1"; still; }   # fluid d: what is open takes part in a flow, as its box (Domain), as what flows (Flow) or as what is in the way (Effector). 1 when a closed "Simulation Nodes" is above it
turned() { # turned glass mint 0 0 0.7  0.5 0.5 0.68: a round part like "part", but with 96 sides, because one looks through it
  op "add cylinder"; at 640 600; key F9; still; put 850 649 96; key Escape; still; name "$1"; place "${@:3:3}" 0 0 0 "${@:6:3}"; at 640 600; key ctrl+a; still; key s; still
}
glass() { # a glass out of round parts, and over it a brass tank with a spout and all the water in it, which begins a little away from its wall
  turned a-inside - 0 0 .8  .43 .43 .65; turned a-room - 0 0 2.33  .55 .55 .4; turned a-hole - 0 0 1.65  .1 .1 .4
  turned glass - 0 0 .695  .5 .5 .675; carve 0 a-inside; round 1 0.018 4; smooth; fluid e 1
  turned tank - 0 0 2.175  .62 .62 .325; carve 0 a-room; carve 1 a-hole; round 2 0.02 4; smooth; fluid e 1
  turned spout - 0 0 1.71  .165 .165 .2; carve 0 a-hole; round 1 0.02 4; smooth; fluid e 1
  turned water - 0 0 2.215  .51 .51 .26; fluid f; click 1505 577; still; key l; still
  op "add cube"; name box; place 0 0 1.24  0 0 0  .68 .68 1.26; fluid d; click 1505 577; still; key l; still
}
low() { at 1480 800; xdotool click --repeat 60 --delay 25 5; still; }                                # to the end of the settings on the right
high() { at 1480 800; xdotool click --repeat 60 --delay 25 4; still; }
shell() { # one closed copy of the whole robot, for what falls on it, with few faces and with a thicker aerial. It isn't seen in pictures
  op "add uv sphere"; name post; place 0 0 2.05  0 0 0  .06 .06 .17
  put 1480 57 ""; at 640 500; key a; still; key shift+d; still; key Escape; still; op "convert mesh"; op "join"; name shell
  modifier remesh; put 1503 387 0.02; fold 0; op "convert mesh"; pick post; at 640 850; key Delete; still
}
obstacle() { click 1332 599; still; click 1470 321; still; }          # cloth can't go through what is open
cloth() {
  shell; pick shell; obstacle; put 1505 832 60; sign 1579 123                              # rough, so that the blanket doesn't slide for ever
  floor; obstacle
  op "add grid"; at 640 600; key F9; still; put 850 649 130 130 2.6; key Escape; still; name blanket; place 0.05 -0.03 2.26  2 -2 24
  click 1332 599; still; click 1470 343; still
  low; click 1366 912; still; low; put 1505 649 4; put 1505 708 0.015; click 1394 806; still; put 1505 859 0.006
  # It looks 12 times in each picture where the threads touch. With 8 times, a few folds go on trembling. And the air gets thicker once the blanket hangs, so that no fold goes on swinging
  high; put 1505 515 12
  local at; for at in "90 2" "130 150"; do frame ${at% *}; put 1505 620 ${at#* }; at 1505 620; key i; still; done; frame 1
  low; click 1366 568; still; low; put 1513 357 400; click 1470 453; still; steady 6600
  save cloth; frame 390; export_obj cloth almost; frame 400; export_obj cloth end
  measure cloth
}
wool() { # what the blanket is made of: finer threads, a centimetre thick, and red and white. And its film
  pick blanket; frame 60; seen 1; key KP_Decimal; still; click 1332 599; still; high; shot cloth; frame 1
  op "shade smooth"; modifier "subdivision surface"; modifier solidify
  click 1332 683; still; high; click 1476 384; still; put 1424 384 wool; click 1457 510; still; click 1027 576; still
  colour 1509 559 b02a20; colour 1509 584 efe3c8; put 1509 609 24; put 1509 659 0.95
  cycles 0.05 64; lights; eye 2.3 -5.9 1.7  0 0 1.13  58; save cloth; film cloth 1 120 900 600; film cloth-still 400 400 1500 1000
}

rock() { # rock stone-1 0.7 0 0.1  0 0 40  .2 .16 .13  3: a stone with its name, its place, how it is turned, how large it is, and which one of many random shapes
  op "add ico sphere"; at 640 600; key F9; still; put 851 650 2; key Escape; still; name "$1"; place "${@:2:9}"
  at 640 600; key Tab; still; op randomize; key F9; still; fill 0.3 . . "${11}"; key Escape; still; key Tab; still
  modifier "subdivision surface"; put 1503 389 3 3; fold 0; op "shade smooth"
}
image() { # image mossy_rock_diff_1k.jpg: the colour of the material that is open comes from a picture
  click 1457 510; still; click 1023 642; still; click 1500 535; still; file work/in "$1"
}
ground() { # the ground of the forest, as 20 by 20 pieces of 2 metres. It is turned as far as the camera is, so that its far end is level in the picture
  op "add plane"; name ground; material ground 5a4a3a 0 0.9; image forrest_ground_01_diff_1k.jpg
  place -19 -19 0  0 0 7  1 1 1; row 0 20 2 0 0; row 1 20 0 2 0
}
log() { # log log-1 0.4 0 0.3  0 60 0: its name, its middle, and how it is turned
  op "add cylinder"; at 640 600; key F9; still; put 850 649 24; key Escape; still; name "$1"; place "${@:2:6}" .085 .085 .55; smooth; round 0 0.012 3
}
campfire() {
  local i spot
  for i in $(seq 0 10); do
    read -ra spot <<< "$(python3 -c "import math; a=$i*math.tau/11; s=1+.25*math.sin($i*2.3); print(f'{.92*math.cos(a):.3f} {.92*math.sin(a):.3f} .07  0 0 {math.degrees(a)+90+17*math.sin($i*5):.1f}  {.25*s:.3f} {.17*s:.3f} {.15*s:.3f}')")"
    rock "stone-$i" "${spot[@]}" "$i"
    if [ "$i" = 0 ]; then material stone 8a8a80 0 0.85; image mossy_rock_diff_1k.jpg; else wear stone; fi
  done
  for i in 0 1 2 3 4; do
    read -ra spot <<< "$(python3 -c "import math; a=.4+$i*math.tau/5; print(f'{.3*math.cos(a):.3f} {.3*math.sin(a):.3f} .36  0 {-38-3*$i:.1f} {math.degrees(a):.1f}')")"
    log "log-$i" "${spot[@]}"
    if [ "$i" = 0 ]; then material bark 5a4030 0 0.9; image bark_brown_02_diff_1k.jpg; else wear bark; fi
  done
}
fire() {
  together; place -1.02 .5 0  0 0 38; ground; campfire
  op "add uv sphere"; name flame; place 0 0 .16  0 0 0  .24 .24 .06
  op "quick smoke"; at 640 600; key F9; still; click 845 648; still; click 805 715; still; key Escape; still; name smoke; place .8 0 2.2  0 0 0  1.9 1.3 2.24   # out of the flat ball between the logs come smoke and fire, in a room of 3.8 by 2.6 by 4.5 metres
  op "wind"; name wind; place -2 0 1  0 90 0  1 1 1; click 1332 571; still; put 1504 475 0.8
  pick flame; click 1332 599; still; high; put 1504 749 1.2                                       # how much there is to burn
  pick smoke; click 1332 599; still; high; put 1505 602 160; low                                 # how fine it is: 160 steps along the longest side, and even finer details added to that
  click 1394 608; still; put 1504 782 120; click 1504 835; still; key a; still; low
  put 1504 477 1 3 0.1; click 1380 600; still; put 1503 629 .45 .6 .7; click 1380 600; still; low                    # how it rises, how fast it burns, how much smoke it makes and how it whirls
  click 1470 857; sleep 5; steady 1800; unseen flame
  cycles 0.04 96; pick smoke; click 1332 683; still; high; click 1366 507; still; put 1510 621 3; put 1510 771 28       # how thick the smoke is, and how strongly the fire glows
  sky 2a4a66 1.2; eye 1 -6.3 2.1  .2 .2 1.05  46; save fire
  pick smoke; click 1332 599; still; high; frame 90; at 640 500; key KP_0; still; shot fire; frame 1
  film fire 60 119 900 600; cycles 0.015 384; film fire-still 100 100 1500 1000
  unseen smoke; film fire-out 100 100 1500 1000; unseen smoke                                 # the same without the fire, to see how much light it gives
  measure fire
}
glassy() { # glassy glass f4fffb 1.45: a new material that one looks through, its colour, and how strongly it bends the light
  click 1332 683; still; high; click 1476 384; still; put 1424 384 "$1"; click 1520 474; still; click 1305 607; still; colour 1513 534 "$2"; put 1513 559 0 . . "$3"
}
water() {
  together; place .35 1.9   # the robot steps back and to the side, because the glass comes to its place
  rm -rf ~/work/cache/water; glass; high; put 1505 602 128 2.5; put 1505 668 2 4 1           # how fine the water is, how fast the time goes, and how small its steps are
  low; put 1505 403 0.78; put 1505 511 3; put 1505 808 170        # with grains of 0.78 the water stays as much as it was. With 0.74 a quarter of it got lost, and with 0.82 it became a third more
  click 1505 860; still; key a; still; low; put 1451 729 /home/person/work/cache/water; click 1470 882; sleep 5
  until [ -s ~/work/cache/water/mesh/fluid_mesh_0170.bobj.gz ]; do sleep 2; done; steady 60; frame 50; seen 1; key Home; still; shot water; frame 1; save water
  pick glass; glassy glass f4fffb 1.45; pick box; op "shade smooth"; modifier smooth; put 1503 535 6; glassy water e6fbff 1.33; pick tank; wear brass; pick spout; wear brass
  local i; for i in a-inside a-room a-hole water; do hidden $i; done
  floor; cycles 0.05 96; lights; sky 2f5249 1; eye 0.9 -6.3 1.5  0 0.3 1  62 2 6.3; save water; export_obj water scene
  film water 1 120 900 600; film water-still 170 170 1500 1000
  # The full glass as one thing without the solver, for the last picture
  frame 170; pick box; op "convert mesh"; pick glass; also box; op "convert mesh"; op "join"; name drink; free; save drink
  measure water
}
lump() { op "add $2"; name "$1"; place "${@:3}"; }                  # lump fox-head uvsphere 0 -.16 .97  0 0 0  .155 .16 .135: a shape to build with, without a material
fox() { # a sitting fox out of balls and cones, which are melted into one body
  local s i spot
  lump fox-hips uvsphere 0 .17 .27  0 0 0  .24 .27 .26; lump fox-back uvsphere 0 .06 .5  20 0 0  .185 .19 .36
  lump fox-chest uvsphere 0 -.08 .58  0 0 0  .16 .14 .22; lump fox-neck uvsphere 0 -.09 .82  8 0 0  .125 .125 .17
  lump fox-head uvsphere 0 -.14 .99  0 0 0  .148 .14 .12; lump fox-muzzle uvsphere 0 -.25 .94  10 0 0  .076 .15 .066; lump fox-brow uvsphere 0 -.2 .985  0 0 0  .085 .09 .07; lump fox-tip uvsphere 0 -.395 .925  0 0 0  .036 .04 .032
  for s in - ""; do
    lump fox-cheek${s}1 uvsphere ${s}.075 -.17 .945  0 0 ${s:-+}20  .078 .1 .072
    lump fox-ear${s}1 cone ${s}.095 -.075 1.17  6 ${s}13 0  .085 .05 .15
    lump fox-leg${s}1 uvsphere ${s}.085 -.15 .3  0 0 0  .055 .062 .32; lump fox-paw${s}1 uvsphere ${s}.085 -.205 .04  0 0 0  .058 .085 .042
    lump fox-thigh${s}1 uvsphere ${s}.17 .12 .2  0 0 0  .1 .2 .19; lump fox-foot${s}1 uvsphere ${s}.19 -.08 .04  0 0 0  .055 .14 .042
  done
  # The tail lies around its left side: balls along a curve, thick in the middle
  for i in $(seq 0 15); do
    read -ra spot <<< "$(python3 -c "import math; t=$i/15; a=1.35-2.35*t; r=.05+.075*math.sin(math.pi*min(1,t*1.12))**.8 if t<.9 else .06-.35*(t-.9); print(f'{.02+.42*math.cos(a)*(.55+.45*min(1,t*3)):.3f} {.04+.46*math.sin(a):.3f} {r+.01:.3f}  0 0 0  {r:.3f} {r:.3f} {r:.3f}')")"
    lump "fox-tail$i" uvsphere "${spot[@]}"
  done
  at 640 500; key a; still; op "join"; name fox; at 640 600; key ctrl+a; still; key a; still
  modifier remesh; put 1503 387 0.014; fold 0; modifier smooth; put 1493 443 10; op "convert mesh"; op "shade smooth"
}
comb() { # comb 0 120 1: which brush in the row for hair, how large, and how strong. 0 combs, 2 lets it grow, 7 makes it smooth
  click $((30 + 57 * $1)) 880; still; put 212 84 "$2" "$3"; at 640 500
}
coat() {
  # Where the pictures lie on its skin, and then short hair everywhere
  at 640 600; key Tab; still; key a; still; op "smart uv project"; put 581 422 30; put 581 496 0.005; key Return; still; key Tab; still; save fox   # in many small pieces that lie flat. In large ones some places lie on top of each other, and there some hairs got lost
  op "quick fur"; at 640 600; key F9; still; click 850 650; still; key h; still; put 850 672 0.02 0.0006; click 771 760; still; click 771 782; still; key Escape; still   # without the two boxes that make it untidy
  name hair
  click 1332 543; still; put 1493 812 0.12                         # the screen shows every eighth hair, so that the comb is quick
  click 103 57; still; click 90 123; still; click 1046 84; still    # hair can be combed in the sculpting too, and the same on both sides
}
can() { # one tin can: a painted cylinder with steel edges
  op "add cylinder"; at 640 600; key F9; still; put 850 649 48; key Escape; still; name can; place 0 0 .12  0 0 0  .1 .1 .12; at 640 600; key ctrl+a; still; key s; still
  smooth; modifier bevel; put 1503 409 0.01 3; click 1380 572; still; put 1504 673 1            # its round edges take the second material
  wear mint; click 1580 299; still; click 1455 324; still; coat_of steel
}
tired() { low; put 1505 "$1" 0.1 0.7; click 1394 $(($1 + 53)); still; high; }                    # tired 910, which is where these settings are: how fast its way and its turning wear off, and what hardly moves is let to rest
coat_of() { click 1366 423; still; say "$1"; still; key Return; still; }                       # the same as "wear", for something with two materials
stack() { # 105 cans in 14 rows, each a copy of the one before, moved with the keyboard. Every row has its own colour
  # Blender keeps 1 mm around everything, so there are 2 mm between two rows. Without them the whole tower jumped up before the ball came
  local row n x=0 z=0 to_x to_z first=1 colours=(mint white red white brass white mint white red white brass white mint red)
  for row in $(seq 0 13); do for n in $(seq 0 $((13 - row))); do
    to_x=$((row * 1025 + n * 2050)); to_z=$((row * 242))
    if [ $first = 1 ]; then first=0; else
      at 640 500; key shift+d; say "$(python3 -c "print(($to_x - $x) / 10000)")"; key Tab Tab; say "$(python3 -c "print(($to_z - $z) / 1000)")"; key Return; still
      [ "$n" != 0 ] || { click 1332 683; still; click 1455 304; still; coat_of "${colours[$row]}"; }
    fi
    x=$to_x z=$to_z
  done; done
}
fall() {
  together; place -2.9 2.4                                     # the robot watches from behind
  can; place -1.33 0 .121  0 0 0  1 1 1
  click 1332 599; still; click 1470 431; still; click 1380 790; still; click 1453 820; still; put 1505 842 0.001   # it keeps a gap of only a millimetre around itself
  click 1380 897; still; tired 910                                                                           # on a floor without any roughness a can would roll for ever, so its turning wears off
  stack
  op "add uv sphere"; name ball; place 0.15 -4.4 .75  0 0 0  .34 .34 .34; at 640 600; key ctrl+a; still; key s; still; op "shade smooth"; wear steel
  click 1332 599; still; click 1470 431; still; tired 901; put 1505 577 60; click 1453 621; still                   # it weighs 60 kilos, and until it hits it does what the keys on the timeline say
  local at; for at in "1 -4.4" "12 -0.48" "23 3.44"; do frame ${at% *}; click 1332 515; still; put 1493 381 ${at#* }; at 640 500; key i; still; done
  frame 11; click 1332 599; still; at 1453 621; key i; still; frame 12; click 1453 621; still; at 1453 621; key i; still; frame 1
  floor 25; click 1332 599; still; click 1470 431; still; click 1505 516; still; key p; still
  click 1332 359; still; click 1366 580; still; put 1505 759 20 20; click 1380 812; still; put 1517 861 500; click 1470 898; sleep 3; steady 1200   # it looks twenty times in each picture, and then works everything out
  save fall; frame 1; export_obj fall start; frame 490; export_obj fall almost; frame 500; export_obj fall end; frame 1
  cycles 0.05 64; lights; eye 3.6 -7.8 2.1  -0.1 0.1 1.42  44; save fall; frame 16; at 640 500; key KP_0; still; shot fall; frame 1
  film fall 1 100 900 600; film fall-hit 16 16 1500 1000; film fall-still 500 500 1500 1000
  measure fall
}
frame() { put 1012 924 "$1"; }                                       # go to a picture on the timeline
groom() {
  coat
  seen 3; comb 2 170 0.35; stroke "620 330 1" "700 420 1" "800 560 1" "860 650 1"; stroke "540 400 1" "530 560 1"; stroke "620 420 1" "700 600 1"   # longer on the neck, the chest and the back
  stroke "560 750 1" "700 730 1" "860 730 1" "920 700 1" "860 740 1" "700 740 1" "560 770 1"                                                      # and longest on the tail
  seen 7; stroke "690 262 1" "780 330 1" "800 400 1" "775 540 1" "720 640 1"
  # Now the comb: from the nose to the back, and down
  seen 3; comb 0 90 1; stroke "440 330 1" "524 275 1" "590 250 1"; stroke "455 345 1" "530 335 1" "640 330 1"; stroke "470 355 1" "540 365 1"
  comb 0 60 1; stroke "605 300 1" "593 180 1"; stroke "620 290 1" "600 190 1"
  comb 0 150 1; stroke "642 320 1" "773 505 1" "860 660 1"; stroke "590 360 1" "707 594 1"; stroke "524 365 1" "504 502 1" "524 640 1"; stroke "668 480 1" "640 633 1"; stroke "740 540 1" "790 670 1"
  comb 0 90 1; stroke "557 520 1" "550 700 1"; stroke "520 560 1" "530 700 1"
  comb 0 120 1; stroke "890 700 1" "720 690 1" "472 745 1"; stroke "880 740 1" "720 730 1" "472 755 1"; stroke "865 775 1" "720 775 1" "500 770 1"
  seen 7; stroke "616 248 1" "734 274 1" "799 392 1" "773 549 1" "700 675 1"; stroke "838 287 1" "878 418 1" "838 562 1" "715 690 1"; stroke "660 250 1" "760 350 1" "750 500 1" "700 660 1"
  comb 0 90 1; stroke "590 700 1" "590 549 1"; stroke "590 484 1" "590 287 1"
  seen 1; stroke "590 400 1" "590 620 1"; stroke "557 540 1" "550 750 1"; stroke "520 640 1" "500 750 1"; stroke "570 300 1" "520 330 1"
  comb 4 110 0.3; stroke "590 270 1" "590 310 1"; stroke "590 440 1" "590 560 1"; seen 3; stroke "500 290 1" "560 260 1"; stroke "700 560 1" "760 620 1"   # and where it lies flat on the skin, up a little
  shot fur
}
dress() { # the colours of the fox, painted on its skin: orange, and then a darker back, a white front and tail, black feet and ears
  pick fox; click 1332 683; still; high; click 1476 384; still; put 1424 384 fur; click 103 57; still; click 90 193; still
  click 629 57; still; click 713 131; still; click 765 154; sleep 0.5; still   # a new picture for the colour of what is painted on
  put 705 85 fox-colours; click 706 177; still; put 720 485 c2611fff; at 560 220; still; click 721 273; still; click 721 273; still; key Escape; still
  click 1187 84; still; at 640 500
  seen 3; paint 0 8f3d10 150 0.6; stroke "650 330 1" "773 505 1" "850 650 1"; stroke "545 262 1" "610 250 1"; stroke "880 690 1" "720 680 1"
  paint 2 f0e6d6 100 1; stroke "472 765 1" "505 745 1"; stroke "472 775 1" "520 775 1"
  seen 1; paint 0 f0e6d6 120 1; again 2 "590 390 1" "590 580 1"; paint 2 f0e6d6 70 1; again 2 "590 380 1" "590 560 1"; stroke "590 358 1" "550 345 1"; paint 0 f0e6d6 60 1; again 2 "590 365 1" "530 340 1"
  paint 2 1a120e 60 1; stroke "550 640 1" "550 785 1"; paint 0 1a120e 60 1; again 2 "550 620 1" "550 785 1"; again 2 "495 750 1" "495 785 1"; again 2 "532 172 1" "540 205 1"
  object
}
fur() {
  fox; pick fox; at 640 500; key KP_Decimal; still; groom; object; dress
  # The hair takes its colour from the place on the skin where it grows
  pick hair 1; click 1332 655; still; high; click 1476 384; still; put 1424 384 hair; click 1457 510; still; click 1023 642; still; click 1373 535; still; say fox; still; key Return; still
  click 1509 685; still; at 1300 300; xdotool click --repeat 40 --delay 25 4; still; click 984 65; still; put 1462 735 surface_uv_coordinate
  click 1332 543; still; high; put 1493 737 95000
  # Where the comb pressed the hair flat it lies in the skin, so this lifts it out again by 4 mm
  modifier "shrinkwrap hair"; low; click 1480 742; still; choose fox; low; put 1493 792 0.004 0 1; high
  # Between the places I combed Blender adds hairs, and gives them a colour from the wrong place at the edges of the painted picture. This looks it up again
  modifier "attach hair"; low; click 1475 625; still; choose fox; low; click 1380 870; still; low; put 1517 842 surface_uv_coordinate; high
  op "add cube"; name start; material black 050505 0 0.12; at 640 600; key Delete; still
  local s; for s in - ""; do part eye.$s uvsphere black ${s}.066 -.255 1.005  0 0 0  .024 .024 .024; op "shade smooth"; done
  part nose uvsphere black 0 -.43 .928  0 0 0  .026 .02 .019; op "shade smooth"
  pick fox; also nose "eye.*"; at 640 500; key ctrl+p; still; key Return; still                # where the fox goes, they go
  also hair; group fox
  save fox painted; export_usd fur fox
  floor; cycles 0.03 128; lights; eye 1.9 -4.2 1.5  0.12 0 0.6  70; film fur 1 1 1500 1000; look 1.1 -1.5 1.35  0.02 -0.2 0.93  70; film fur-near 1 1 1500 1000
  # For the last picture the hair becomes fixed. Otherwise it is worked out again in each picture, and stayed behind there when the fox had moved
  pick hair 1; click 1332 543; still; high; put 1493 812 1; steady 60; op "convert curves"; steady 60; save fox
  measure fur
}
plant() { # plant fern fern_02_1k.gltf: some plants of one kind out of a file, far below the ground, in a collection with that name
  op "import gltf"; file work/in/plants "$2"
  group "$1"; at 640 500; key g; key z; say -60; key Return; still
}
group() { at 640 600; key ctrl+g; still; key F9; still; put 850 650 "$1"; key Escape; still; }       # what is chosen becomes a collection with that name
hills() { # 26 metres of hilly ground, and a path that winds over it
  op "add grid"; at 640 600; key F9; still; put 850 649 160 160 26; key Escape; still; name hill
  modifier displace; click 1494 362; still; clouds 5 1; put 1504 459 2.6; fold 0; op "shade smooth"
  op "add grid"; at 640 600; key F9; still; put 850 649 3 90 1; key Escape; still; name path; place 0 0 0  0 0 0  .8 30 1; at 640 600; key ctrl+a; still; key s; still
  modifier displace; click 1494 362; still; clouds 7 1; click 1504 425; still; key x; still; put 1504 481 7; fold 0
  modifier shrinkwrap; click 1504 387; still; key p; still; click 1542 489; still; click 1453 511; still; click 1500 608; still; choose hill; fold 1    # it lies on the hill, wherever it is
  pick path; sign 1579 123                                                         # and it isn't in the pictures. Only the plants know about it
}
clouds() { click 1332 719; still; click 1498 359; still; key c; still; put 1504 715 "$1" "$2"; click 1332 543; still; }   # clouds 5 1: a cloudy pattern, how large it is and how fine
choose() { say "$1"; still; key Return; still; }                      # out of a list that is open
meadow() { # a second skin on the hill, which isn't seen and carries the plants. How far a place is from the path says whether something grows there. meadow 1: how many closed settings the hill has already
  local m=$((27 * $1 - 27)); PLANTED=$m
  pick hill; at 640 500; key shift+d; still; key Escape; still; name field; key Tab; still; key a; still; op "assign to new group"; key Tab; still
  apart $1 path 0.23 0.55                                                                  # the hill has a point every 16 cm, so a smaller distance lets a few onto the path
  modifier "scatter on surface"; click 1551 $((496 + m)); still; put 1493 $((496 + m)) Group; click 1453 $((521 + m)); still
  click 1517 $((626 + m)); still; click 1480 $((651 + m)); still; choose fern; click 1395 $((717 + m)); still; click 1370 $((742 + m)); still; click 1396 $((916 + m)); still; click 1380 $((916 + m)); still     # one plant out of the collection at each place, turned and sized by chance
  low; put 1493 415 0.02; put 1493 750 6 6 180; put 1493 840 0.5; high; put 1493 $((471 + m)) 2.5                          # the screen shows every fiftieth one
}
apart() { # apart 1 path 0.05 0.4: how far each point of the open thing is from another thing, as a number between 0 and 1, which the settings below it can use
  local m=$((27 * $1 - 27))
  modifier "vertex weight proximity"; click 1500 $((394 + m)); still; choose Group; click 1500 $((419 + m)); still; choose "$2"; click 1500 $((455 + m)); still; key g; still
  click 1541 $((479 + m)); still; put 1503 $((505 + m)) "$3" "$4"; fold "$1"
}
unseen() { pick "$1"; sign 1579 123; }                     # out of the pictures, or into them again. Only what is in them goes into a USD file
sow() { # sow grass 40 1 2: the same for another kind, how many of them stand on a square metre, how large they are, and a number for the dice. Two more numbers, as in "apart", keep it further from the path
  pick field; at 640 500; key shift+d; still; key Escape; still; name "field-$1"; click 1332 543; still; high; put 1493 $((471 + PLANTED)) "$2"; put 1493 $((571 + PLANTED)) "$4"; click 1480 $((651 + PLANTED)); still; choose "$1"
  low; put 1493 590 "$3" "$3" "$3"; high
  [ $# -lt 6 ] || { fold $((PLANTED / 27 + 1)); put 1503 $((505 + PLANTED)) "$5" "$6"; fold $((PLANTED / 27 + 1)); }
}
together() { # the robot as one thing. In parts, what cuts its holes would stay behind when it is moved, because it is hidden and can't be selected
  put 1480 57 ""; at 640 500; key a; still; op "convert mesh"; op "join"; name robot; free
}
stand() { # stand robot hill: the open thing stands on the other one, wherever it is moved to
  pick "$1"; click 1332 627; still; click 1470 300; still; click 1488 506; still; click 1490 362; still; choose "$2"; click 1504 412; still; key p; still; click 1552 448; still
  click 1453 642; still; click 1505 642; still; key z; still                                       # and leans with the slope, so that both feet touch it
}
tiles() { at 640 500; key Tab; still; key a; still; op "cube projection"; at 640 600; key F9; still; put 850 650 "$1"; key Escape; still; key Tab; still; }   # tiles 2: its picture begins again after every two metres
five() { plant fern fern_02_1k.gltf; plant grass grass_medium_01_1k.gltf; plant dandelion dandelion_01_1k.gltf; plant sorrel shrub_sorrel_01_1k.gltf; plant fir fir_sapling_1k.gltf; }
plants() {
  together; five
  hills; meadow 1; sow grass 70 1.7 1; sow dandelion 4 1.5 2; sow sorrel 5 1.5 3; sow fir 0.12 2.4 4 0.8 1.3
  pick hill; tiles 2; material earth 5a4a3a 0 0.9; image forrest_ground_01_diff_1k.jpg
  stand robot hill; place -0.43 -3.25 6  0 0 -8                 # where the path is almost flat
  forest; cycles 0.05 128; sun 8 ffe0b0 50 0 40; eye 1.4 -8.4 2.6  -0.2 -3 0.4  32; save plants
  film plants 1 1 1500 1000; unseen path; export_usd plants before; unseen path; pick field; click 1332 543; still; high; at 640 500; key KP_0; still; shot plants
  # From above, and then the path moves by three metres
  look 0 -0.01 24  0 0 0  36; place . . . 0 0 90; film plants-above 1 1 1500 1000
  pick path; place 3; unseen path; export_usd plants after; unseen path; pick camera; film plants-moved 1 1 1500 1000
  measure plants
}
bone() { # bone thigh.L body  .18 0 .66  .18 -.02 .43: a copy of the last bone, with its name, the bone it hangs on, where it begins and where it ends
  at 640 500; key shift+d; still; key Escape; still; put 1485 299 "$1"; put 1503 367 "${@:3}"; [ "$2" = - ] || { click 1480 629; still; choose "$2"; }
}
bones() { # their names begin with b-
  local s side; put 1480 57 ""; at 640 600; op "add armature"; name bones; key Tab; still; key a; still; click 1332 627; still; put 1485 299 b-root; put 1503 367 0 0 0  0 .3 0; click 1366 598; still
  bone b-foot.L - .18 0 .2  .18 .3 .2; bone b-foot.R - -.18 0 .2  -.18 .3 .2; bone b-body b-root 0 0 .66  0 .3 .66; bone b-head b-body 0 0 1.42  0 .3 1.42; bone b-key b-body 0 .29 1.05  0 .59 1.05
  for s in "" -; do
    side=$([ -z "$s" ] && echo L || echo R)
    bone b-thigh.$side b-body ${s}.18 0 .66  ${s}.18 -.02 .43; bone b-shin.$side b-thigh.$side ${s}.18 -.02 .43  ${s}.18 0 .2
    bone b-arm.$side b-body ${s}.47 0 1.2  ${s}.47 .02 .98; bone b-fore.$side b-arm.$side ${s}.47 .02 .98  ${s}.47 0 .74; bone b-hand.$side b-fore.$side ${s}.47 0 .74  ${s}.47 0 .5
  done
}
also() { local some; for some in "$@"; do op "select pattern"; key ctrl+a; say "$some"; key Return; still; key Return; still; done; }    # also "head*": select everything whose name begins like that too
melted() { pick "$2"; also "${@:3}"; op "join"; name "$1"; free; }                                   # melted tin-head head "head*": all these become one thing
posing() { pick bones; click 103 57; still; click 90 127; still; }
knee() { # knee L: whatever the foot does, the two bones above it follow
  put 1480 57 "b-shin.$1"; at 1450 160; xdotool click --repeat 40 --delay 20 5; still; click 1510 198; still
  click 1332 654; still; click 1470 300; still; click 1349 397; still; click 1490 362; still; choose bones; click 1490 386; still; choose "b-foot.$1"; put 1503 458 2
}
hung() { # hung tin-head b-head: the whole of a tin part goes with one bone
  pick "$1"; at 640 500; key Tab; still; key a; still; op "assign to new group"; key Tab; still; click 1332 655; still; twice 1440 367; still; key ctrl+a; say "$2"; key Return; still
  modifier armature; click 1480 362; still; choose bones
}
beat() { # beat 17 b-foot.L y -.15 rx 10: at this picture, this bone is moved that far from where it began, or turned that much, and the timeline keeps it
  frame "$1"; at 640 500; key alt+a; also "$2"; at 640 500; key alt+g alt+r; still; shift 2
  while [ $# -gt 0 ]; do
    if [ ${#1} = 2 ]; then key r "${1:1}"; else key g "$1"; fi
    say "$2"; key Return; still; shift 2
  done
  key i; still
}
steady_pace() { at 640 955; key a; still; key t; still; key l; still; }                              # what is chosen moves at one speed, instead of starting and ending gently
rig() {
  put 1480 57 ""; at 640 500; key a; still; op "convert mesh"
  melted tin-head head "head*"; melted tin-key key-shaft "key*"; melted tin-body body "body*" neck
  local s; for s in L R; do melted tin-hand.$s hand.$s "hand*.$s"; melted tin-foot.$s foot.$s "foot*.$s"; done
  bones; key Tab; still; posing; knee L; knee R; object
  pick bones; also "arm.*" "leg.*"; at 640 500; key ctrl+p; still; click 531 640; steady 60
  hung tin-head b-head; hung tin-key b-key; hung tin-body b-body
  for s in L R; do hung tin-hand.$s b-hand.$s; hung tin-foot.$s b-foot.$s; done
  save bones
}
stride() { # 32 pictures for two steps of 30 centimetres. Only the feet, the body, the arms and the key are told where to be, never a knee
  posing; put 1480 57 ""; seen 3
  beat 1 b-foot.L y -.15; beat 17 b-foot.L y -.15; beat 25 b-foot.L y -.45 z .09 rx -10; beat 33 b-foot.L y -.75
  beat 1 b-foot.R y .15; beat 9 b-foot.R y -.15 z .09 rx -10; beat 17 b-foot.R y -.45; beat 33 b-foot.R y -.45
  beat 1 b-root y 0; beat 33 b-root y -.6; steady_pace
  beat 1 b-key ry 0; beat 17 b-key ry 90; beat 33 b-key ry 180; steady_pace
  beat 1 b-body z -.05 rz -4; beat 9 b-body z -.015 x .025; beat 17 b-body z -.05 rz 4; beat 25 b-body z -.015 x -.025; beat 33 b-body z -.05 rz -4
  beat 1 b-head rz 4 rx 3; beat 9 b-head rx -2; beat 17 b-head rz -4 rx 3; beat 25 b-head rx -2; beat 33 b-head rz 4 rx 3
  beat 1 b-arm.L rx 25; beat 17 b-arm.L rx -25; beat 33 b-arm.L rx 25; beat 1 b-arm.R rx -25; beat 17 b-arm.R rx 25; beat 33 b-arm.R rx -25
  beat 1 b-fore.L rx -12; beat 17 b-fore.L rx -35; beat 33 b-fore.L rx -12; beat 1 b-fore.R rx -35; beat 17 b-fore.R rx -12; beat 33 b-fore.R rx -35
  object
}
boardwalk() { # wooden planks, and behind them a rope with a small lamp every 60 centimetres. All of it repeats after one double step, so that the film can start again without a jump
  local n=0 tone; for tone in 33241c 2b1d17 3b2a20; do
    part plank$n cube mint 0 $(python3 -c "print(-9.9+.2*$n)") -.03  0 0 0  1.25 .094 .03; material paint$n $tone 0 0.42; smooth; round 0 0.012 3; row 1 26 0 .6 0
    for side in -1.12 1.12; do part nail$n$side uvsphere brass $side $(python3 -c "print(-9.9+.2*$n)") .001  0 0 0  .016 .016 .008; op "shade smooth"; free; row 0 26 0 .6 0; done
    n=$((n + 1))
  done
  local far; for far in "1 ffc070 1.9 .5" "2 9fffd8 3.1 1.1" "3 ff7a50 4.3 1.7"; do                       # lights far away, which walk along like the moon does
    read -ra far <<< "$far"; part far-${far[0]} uvsphere mint -30 -50 ${far[3]}  0 0 0  .13 .13 .13; material far-${far[0]} ${far[1]} 0 0.5; shine ${far[1]} 14; free; row 0 40 0 ${far[2]} 0
  done
  part post cylinder steel -1.05 -9.6 .5  0 0 0  .025 .025 .5; smooth; free; row 0 26 0 .6 0
  part rail cylinder rubber -1.05 -2 .93  90 0 0  .014 .014 9
  part lamp uvsphere mint -1.05 -9.6 1.05  0 0 0  .05 .05 .05; material warm ffd9a0 0 0.3; shine ffc070 9; op "shade smooth"; free; row 0 26 0 .6 0
}
walk() {
  export_obj walk straight; rig; stride
  local at; for at in 1 3 5 7 9 11 13 15 17 19 21 23 25 27 29 31 33; do frame $at; export_obj walk step-$at; done; frame 9; seen 1; key Home; still; key KP_4 KP_4 KP_4 KP_8 alt+z; still; shot walk; key alt+z; still; frame 1        # alt+z shows the bones through the tin
  boardwalk; floor; place 0 0 -.4;
  cycles 0.05 64; lights; sky 16283a 0.6; eye 4.6 -3.4 1.5  0 -.05 1.08  52 1.6 5.6; save walk
  at 640 500; key alt+a; also camera key side back "far*"; at 640 500; key i; still; frame 33; at 640 500; key g; key y; say -.6; key Return; still; key i; still; steady_pace; frame 1; save walk    # camera and lights walk along
  film walk 1 32 900 600; film walk-still 9 9 1500 1000
  measure walk
}
glade() { # ground that is flat where the fire is, and hilly further away
  op "add grid"; at 640 600; key F9; still; put 850 649 160 160 26; key Escape; still; name hill; key Tab; still; key a; still; op "assign to new group"; key Tab; still
  turned path - .3 -1.6 0  2.3 3 .01; hidden path
  pick hill; apart 0 path 0.3 6; at 1450 332; key ctrl+a; still                             # how far each point is from the camp, written down once
  modifier displace; click 1494 362; still; clouds 5 1; put 1504 459 2.6; click 1497 503; still; choose Group; fold 0; op "shade smooth"
}
bring() { at 640 500; op "append"; file "work/$1.blend/$2" "$3"; }       # bring fox Collection fox: take one thing out of another file
picture() { # everything comes together around the fire
  pick ground; at 640 500; key Delete; still; frame 100; pick robot; place -1.45 -.1 0  0 0 52
  five; glade; meadow 1; sow grass 70 1.7 1; sow dandelion 4 1.5 2; sow sorrel 5 1.5 3; sow fir 0.12 2.4 4
  pick hill; tiles 2; material earth 5a4a3a 0 0.9; image forrest_ground_01_diff_1k.jpg
  bring toad Object toad; pick toad; place -.55 -1.55 .2675  0 0 40  .25 .25 .25
  # A glass of water on a stump, in front of the flames
  disc stump .5 -1.55 .19 .27 .2; smooth; round 0 0.03 3; wear bark; disc stump-top .5 -1.55 .386 .235 .008; material wood b98a55 0 0.7
  bring drink Object drink; pick drink; place .5 -1.55 .4  0 0 0  .34 .34 .34
  bring fox Collection fox; pick fox 1; place 1.62 .05 0  0 0 -38  1.15 1.15 1.15                 # last, because what is added after it would come into its collection
  # Evening: a little light from the forest, and a weak blue one like the moon's. The rest comes from the fire
  cycles 0.01 512; forest 16; put 1512 625 0.26; sun 1.7 9fc0ff 45 0 -50
  look .3 -6.2 1.35  .25 .1 .95  45; click 1380 661; still; put 1503 713 5.9; put 1503 774 1; save picture
  at 640 500; key KP_0; still; shot picture; film picture 100 100 3000 2000
  measure picture
}
disc() { # disc stump 0.5 -1.5 0.2 0.3 0.2: a cylinder with 48 sides, with its name, its middle, how wide and how high it is
  op "add cylinder"; at 640 600; key F9; still; put 850 649 48; key Escape; still; name "$1"; place "$2" "$3" "$4"  0 0 20  "$5" "$5" "$6"; at 640 600; key ctrl+a; still; key s; still
}
