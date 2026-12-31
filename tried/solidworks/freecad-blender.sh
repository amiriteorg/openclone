# The picture for the customer, in Blender 5.3.1. freecad.sh has the step that runs these.
# Most of the hand movements are those of tried/maya/blender.sh. Blender loses no key and no click, so they are quicker than FreeCAD's.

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
wear() { click 1332 683; still; click 1366 384; still; say "$1"; still; key Return; still; }    # take one that is there already
fold() { click 1366 $((332 + 27 * $1)); still; }
smooth() { op "shade auto smooth"; }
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
sky() { click 1332 443; still; colour 1507 425 "$1"; put 1507 450 "$2"; }                            # sky 101820 0.5: the light that comes from everywhere
cycles() { click 1332 302; still; click 1529 299; still; key c; still; put 1513 568 "$1" "$2"; }     # before the light and the camera, because it changes their settings. cycles 0.02 256: how much grain is left, and how often it looks at most
film() { # film build 1 1 1500 1000: from which picture to which, and how large
  local end; end=$(printf %04d "$3"); mkdir -p ~/work/out/"$1"; rm -f ~/work/out/"$1"/0*.png
  click 1332 331; still; high; put 1517 325 "$4" "$5"; put 1517 544 "$2" "$3"; put 1465 699 "/home/person/work/out/$1/"
  at 640 500; key ctrl+F12; sleep 5; [ "$(opened | wc -l)" -gt 1 ] || { echo "It doesn't start the pictures."; exit 1; }
  until [ -s ~/work/out/"$1/$end.png" ]; do sleep 1; done; sleep 2; still; key Escape; sleep 1; still # the pictures have a window of their own
}
low() { at 1480 800; xdotool click --repeat 60 --delay 25 5; still; }                                # to the end of the settings on the right
high() { at 1480 800; xdotool click --repeat 60 --delay 25 4; still; }
pick() { put 1480 57 "$1"; click 1415 $((123 + 20 * ${2:-0})); still; }             # take an object from the list at the top right, by its name

soft() { # soft 0.4: every sharp edge gets a round of so many millimetres, as on a real part. Before that, the thin triangles of each flat face become one face.
  # Blender leaves the cylinder and the piston sharp, probably because their smallest edges leave no room
  at 640 500; key Tab; still; key a; still; op "limited dissolve"; at 640 600; key F9; still; put 850 650 0.5; key Escape; still; key Tab; still
  modifier bevel; put 1503 409 "$1" 4; fold 0; modifier "weighted normal"     # and the large faces decide how the light falls on the small ones next to them
}
TURN="2*pi*(frame-1)/72"   # one turn in 72 pictures. In Blender, a number that begins with "#" is a formula
LEAN="#atan2(8*sin($TURN),40+8*cos($TURN))"
parts_in_place() { # the seven parts that FreeCAD wrote, 50 times as large as the real ones. The formulas are those of plan.py
  op "import wavefront"; sleep 2; still; click 1030 333; still; file work/out right.obj; still       # one thing for each part
  pick Base; place 0 0 0  0 0 0  .02 .02 .02; smooth; material wood 5a3018 0 0.35; grain 4a2611 7a4a26
  pick Frame; place 0 0 0  0 0 0  .02 .02 .02; smooth; soft 0.4; material green 12352a 0 0.25
  pick Flywheel; place 0 0 .68  0 "#$TURN" 0  .02 .02 .02; smooth; soft 0.4; material red 7a1410 0 0.25
  pick Crank; place 0 0 .68  0 "#$TURN" 0  .02 .02 .02; smooth; soft 0.25; material steel c3c6ca 1 0.22
  pick Cylinder; place 0 0 1.48  0 "$LEAN" 0  .02 .02 .02; smooth; soft 0.3; material brass d8a550 1 0.2
  pick Nut; place 0 0 1.48  0 "$LEAN" 0  .02 .02 .02; smooth; soft 0.25; wear steel
  pick Piston; place "#-.16*sin($TURN)" 0 "#.68-.16*cos($TURN)"  0 "$LEAN" 0  .02 .02 .02; smooth; soft 0.25; wear steel
}
grain() { # the wood of the board that is open: two browns, in waves along the board that are never quite straight
  click 1457 510; still; click 1366 577; still; colour 1500 620 "$1"; put 1392 595 1; colour 1500 620 "$2"
  click 1457 645; still; at 1000 300; xdotool click --repeat 90 --delay 30 4; still; click 880 395; still                       # what decides between them: a wave
  click 1505 695; still; key y; still; click 1457 745; still; click 1292 62; still; click 1456 795; still; click 904 662; still    # its place on the board, stretched
  at 1450 960; xdotool click --repeat 6 --delay 40 5; still; put 1517 695 28; put 1517 760 .003 .02 .02; put 1513 825 4 6 4 1.5
}
studio() { # a dark room with four large lights, and the camera a little to the left
  cycles 0.03 160; sky 101a17 0.8
  lamp key -3.4 -4.2 3.8  0 0 .9  2.6 330 fff0dc; lamp front .6 -7 1.6  0 0 .7  4 150 ffffff; lamp side 4.2 -2.2 2.4  0 0 .9  2 150 d8efff; lamp back 1.2 3.6 4.2  0 0 1  2.6 380 d6f5e8
  op "add plane"; name floor; place 0 0 -.2  0 0 24  200 200 200; material floor 0c1110 0 0.32
  eye -2.5 -5.6 2.95  0 -.1 .82  58
}
