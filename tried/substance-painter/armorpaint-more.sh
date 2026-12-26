# Three more Substance Painter jobs in ArmorPaint, built from its source of 22 December 2026: sign, line and mend. The points are screen points on a desk
# of 1600 by 1000, docs/trying.md explains it.

RESTLESS=1    # it draws its window all the time

# The hands. The program takes one letter and one click for each picture that it draws, and drops the others, so everything goes slowly.
type_() { xdotool type --clearmodifiers --delay 130 -- "$1"; sleep 0.5; }
slow() { at "$1" "$2"; sleep 0.2; xdotool mousedown "${3:-1}"; sleep 0.25; xdotool mouseup "${3:-1}"; sleep 0.4; }   # a slow click
number() { slow "$1" "$2"; sleep 0.3; key ctrl+a; type_ "$3"; key Return; sleep 0.5; }                               # a number in a slider
item() { slow "$1" "$2"; sleep 0.7; slow "$1" $(($2 + 26 + 26 * $3)); sleep 0.8; steady 8; }                         # item x y n: the nth line of a list
node() { slow 1117 65; sleep 0.5; type_ "$1"; key Return; sleep 0.8; slow "$2" "$3"; sleep 0.5; steady 5; }            # a node from the search, with its corner here
link() { # from the output of one node to the input of another
  at "$1" "$2"; sleep 0.2; xdotool mousedown 1; sleep 0.25
  local i; for i in 1 2 3 4 5; do xdotool mousemove $(($1 + ($3 - $1) * i / 5)) $(($2 + ($4 - $2) * i / 5)); sleep 0.08; done
  sleep 0.25; xdotool mouseup 1; sleep 0.4
}
pull() { # pull x1 y1 x2 y2: drag a handle, and wait at each step until the program has drawn it
  at "$1" "$2"; sleep 0.3; xdotool mousedown 1; sleep 0.4
  local i; for i in 1 2 3 4 5 6 7 8 9 10; do xdotool mousemove $(($1 + ($3 - $1) * i / 10)) $(($2 + ($4 - $2) * i / 10)); sleep 0.15; done
  sleep 0.5; xdotool mouseup 1; sleep 0.8; steady 10
}
drop() { # drag with Ctrl held until after the drop
  xdotool keydown ctrl; sleep 0.3; pull "$@"; xdotool keyup ctrl; sleep 0.5
}
pan() { # move the view: Shift and the middle button
  at "$1" "$2"; xdotool keydown shift; sleep 0.3; xdotool mousedown 2; sleep 0.2
  local i; for i in 1 2 3 4 5 6 7 8 9 10; do xdotool mousemove $(($1 + ($3 - $1) * i / 10)) $(($2 + ($4 - $2) * i / 10)); sleep 0.05; done
  sleep 0.2; xdotool mouseup 2; sleep 0.3; xdotool keyup shift; sleep 0.6
}

# The program
start() { # a fresh start
  pkill -x ArmorPaint; sleep 1; rm -rf ~/.local/share/ArmorPaint ~/program/paint/build/out/data/config.json
  cd ~/program/paint/build/out; app ./ArmorPaint; cd
  local i; for i in $(seq 40); do windows | grep -q ArmorPaint && break; sleep 0.5; done; sleep 3; steady 30; front ArmorPaint; at 640 890; sleep 1
}
settings() { # the keys of Blender, because this desktop keeps Alt and the mouse for itself
  key ctrl+k; sleep 1; steady 5; click 478 584; sleep 0.7; click 579 383; sleep 1; click 478 487; sleep 0.7; click 636 293; sleep 0.7; click 593 371; sleep 0.7
  click 1144 255; sleep 0.7; steady 5
}
pick() { # its own file window: pick folder/ x y
  sleep 1; steady 5; click 800 313; key ctrl+a; type_ "$1"; click 640 719; sleep 1; steady 5; click "$2" "$3"; sleep 0.3; click 1080 719; sleep 1.5; steady 10
}
save_to() { # the same window when it saves: save_to folder/ name
  sleep 1; steady 5; click 800 313; key ctrl+a; type_ "$1"; click 640 719; sleep 0.5; steady 5; key ctrl+a; type_ "$2"; click 1090 719; sleep 1.5; steady 30
}
robot() { # the robot from the FBX file, taken apart by material
  key ctrl+i; pick /home/person/work/in/ 899 370; click 762 483; sleep 0.5; click 870 573; sleep 2; steady 20
}
colour() { slow 1507 783; sleep 0.8; number 1413 707 "$1"; number 1413 735 "$2"; number 1413 763 "$3"; slow 1560 720; sleep 0.8; }  # of the material
stuff() { colour "$3" "$4" "$5"; number 1430 873 "$1"; number 1430 903 "$2"; }   # stuff roughness metal red green blue
new_() { slow 1332 65; sleep 0.5; slow 1396 "$1"; sleep 1; steady 5; }           # Layers, New: 113 is a fill layer
owner() { slow 1529 110; sleep 0.7; slow 1529 "$1"; sleep 1; steady 5; }         # which part the top layer belongs to
clothes() { # plain painted tin, a grey metal and a dark rubber, each as a fill layer on its own part
  stuff 0.4 0 0.05 0.32 0.36; new_ 113; owner 240
  slow 1332 545; sleep 1; stuff 0.35 1 0.55 0.55 0.57; new_ 113; owner 214
  slow 1332 545; sleep 1; stuff 0.8 0 0.03 0.03 0.03; new_ 113; owner 188
}
size() { # 1024 points isn't in the list, so Layers, Edit, Resolution, Custom
  slow 1467 65; sleep 0.8; slow 1350 113; sleep 0.8; slow 1350 269; sleep 1; steady 5
  number 1330 142 "$1"; sleep 1; steady 5; number 1330 170 "$1"; sleep 1; steady 5; slow 1450 720; sleep 0.8
}
export_to() { # File, Export, Textures: one set of pictures for each part. Without Padding: that spoiled the steel and the rubber, in the project too
  local up=${2:-0}                                 # at 2048 points the window has no lines for width and height, so everything is 30 points higher
  mkdir -p "$1"; slow 23 33; sleep 0.8; slow 40 322; sleep 0.8; slow 240 322; sleep 1.5; steady 5
  item 560 $((505 - up)) 3; slow 950 $((565 - up)); save_to "$1" robot
  made "$1"robot_{rubber,steel,tin}_
}
look() { blender -b --factory-startup -P /opt/look.py -- ~/work/out/"$1".png ~/work/in/robot.glb ~/work/out/"$1" near 2>&1 | grep "{"; }
dressed() { start; settings; robot; size 1024; clothes; }   # the size first: changed after the layers were made, it often ended the program

sign() {
  dressed
  slow 95 962; sleep 1; steady 5; slow 57 747; pick /home/person/work/in/ 491 370   # Textures, Import: sign.png
  slow 1332 545; sleep 1; slow 1399 545; sleep 1.5; steady 5                        # a new material, and its nodes
  node "image tex" 700 180
  link 840 225 1148 285; link 840 252 1148 313; steady 5                            # the picture gives the colour, its transparency the opacity
  slow 1399 545; sleep 1; slow 95 715; sleep 1; steady 5                            # close both again
  at 660 500; key 1; sleep 1; pan 660 400 660 503; wheel 660 510 up 9; sleep 1; steady 5   # the belly from the front
  number 52 65 0.6; drop 1558 600 670 513; at 1100 300; sleep 1; steady 5           # drop the material on the belly with Ctrl held: that makes a decal layer
  shot sign-first                                                                   # it lies on the belly, but too large and a little slanted
  pull 738 513 658 513; pull 670 443 670 523                                        # the red and the blue cube: smaller, the same way in both directions
  pull 726 460 722 456                                                              # the green arc turns it
  pull 670 400 670 414                                                              # the blue arrow moves it
  at 1100 300; sleep 1; steady 5; shot sign
  export_to /home/person/work/out/sign/
}

line() {
  dressed
  slow 1332 545; sleep 1; stuff 0.35 0 0.85 0.3 0.04; number 52 65 0.14             # a new material for the stripe, and half its width
  new_ 197; owner 240                                                               # Layers, New, Path, for the tin part
  at 660 500; key 1; sleep 1; pan 660 400 660 679; wheel 660 510 up 12              # the head
  key 9; sleep 1; key 8; sleep 1; steady 5                                          # from behind and a little from above: seen level, a click also takes a point on the far side
  local i; for i in $(seq 24); do
    slow 670 611; at 1100 300; sleep 0.7; steady 8                                  # a point in the middle
    key 6; sleep 0.7; steady 5                                                      # and the view 15 degrees further
  done
  slow 639 611; at 1100 300; sleep 0.7; steady 8                                    # one more point between the last and the first, because a click on a point takes it
  pull 639 611 670 611; at 1100 300; steady 5; shot line-closed                     # drag it onto the first one: the stripe is closed
  key 9; sleep 1; key 2; sleep 1; steady 5; shot line-first                         # the front, seen level
  export_to /home/person/work/tmp/line/                                             # only to measure how even it is
  pull 670 555 670 608; at 1100 300; sleep 1; steady 5; shot line                   # move the point in the front down
  export_to /home/person/work/out/line/
}

unpack() { # NOT in the program: from a GLB it only takes the picture of the first material, here the rubber. This copies the three pictures out of the file, unchanged
  mkdir -p ~/work/old; python3 - <<'PY'
import json, os, struct
data = open(os.path.expanduser("~/work/in/robot-old.glb"), "rb").read()
size = struct.unpack("<I", data[12:16])[0]
head, body = json.loads(data[20:20 + size]), data[28 + size:]
for image in head["images"]:
    view = head["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    open(os.path.expanduser(f"~/work/old/{image['name']}.png"), "wb").write(body[start:start + view["byteLength"]])
PY
}
wrap() { # one of the pictures as the colour of a material, in a fill layer on its own part: wrap picture roughness metal owner
  slow 1332 545; sleep 1; slow 1399 545; sleep 1.5; steady 5; node "image tex" 700 180                # a new material, its nodes, an Image Texture
  slow 760 281; sleep 0.7; type_ "$1"; key Return; sleep 1; steady 5; link 840 225 1148 285; steady 5   # the picture from the list, and its colour to Base Color
  slow 1399 545; sleep 1; steady 5; number 1430 873 "$2"; number 1430 903 "$3"; new_ 113; owner "$4"; steady 10
}
mend() {
  start; settings
  key ctrl+i; pick /home/person/work/in/ 797 370; click 614 483; sleep 0.6; click 867 543; sleep 3; steady 30   # robot-old.glb, with Import Textures
  at 660 500; key 1; sleep 1; pan 660 400 660 500; wheel 660 510 up 2; at 1100 300; sleep 1; steady 5; shot mend-opened   # the rubber's picture is on everything
  unpack; start; settings; robot
  slow 95 962; sleep 1; steady 5; local x; for x in 491 593 695; do slow 57 747; pick /home/person/work/old/ $x 370; done   # Textures, Import: the three pictures
  wrap rubber 0.8 0 188; wrap steel 0.35 1 214; wrap tin 0.45 0 240
  slow 95 715; sleep 1; steady 5; slow 1410 110 3; sleep 1; slow 1252 157; sleep 1; steady 10          # the shelf away, and To Paint Layer for the tin
  at 660 500; key 1; sleep 1; pan 660 400 660 592; wheel 660 510 up 12; at 1100 300; sleep 1; steady 5; shot mend-before   # the chest from the front
  export_to /home/person/work/out/mend-before/ 30
  slow 18 292; sleep 1; steady 5; number 52 65 0.16; number 205 65 1; number 300 65 0.5                # the clone tool, with a soft edge
  slow 607 65; sleep 1; slow 670 624; at 1100 300; sleep 1; steady 5                                   # Set Source, a little above the scratch
  pull 670 660 374 764; pull 670 660 968 555                                                           # from the middle to the left, and to the right
  pull 670 662 380 764; pull 670 662 960 560                                                           # and once more, a thin line was left
  pull 440 737 380 757; pull 900 575 961 553                                                           # two short ones for the hairlines at both ends
  at 1100 300; sleep 1; steady 10; shot mend
  key 4; sleep 0.7; key 4; sleep 0.7; key 4; sleep 1; steady 8; shot mend-edge-left                    # the scratch went on over the edges
  local i; for i in 1 2 3 4 5 6; do key 6; sleep 0.7; done; sleep 1; steady 8; shot mend-edge-right
  export_to /home/person/work/out/mend/ 30
}
