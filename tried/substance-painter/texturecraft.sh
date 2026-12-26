# The ten Substance Painter jobs in TextureCraft 0.7.4. The points are screen points on a desk of 1600 by 1000, docs/trying.md explains it.
# Run "start" before each job. These pass a project on, in this order: bake, material, wear, export_ and paint, later.

window_for_files() { # TextureCraft has no file window of its own, it asks the desktop for one, and this desktop has none. This answers in its place, with the plain window of Tk
  mkdir -p ~/bin; cat > ~/bin/zenity <<'PY'
#!/usr/bin/python3
# The desk has no file window of its own, and TextureCraft asks the desktop for one. This answers in zenity's place, with the plain file window of Tk.
import ctypes, ctypes.util, sys
open("/tmp/zenity.log", "a").write(repr(sys.argv[1:]) + "\n")
asked = {}
words = sys.argv[1:]
for index, word in enumerate(words):
    name, equals, value = word.partition("=")
    asked[name] = value if equals else (words[index + 1] if index + 1 < len(words) and not words[index + 1].startswith("--") else "")
if "--file-selection" not in asked:
    sys.exit(0)
tcl, tk = ctypes.CDLL("libtcl8.6.so"), ctypes.CDLL("libtk8.6.so", ctypes.RTLD_GLOBAL)
tcl.Tcl_CreateInterp.restype = tcl.Tcl_GetStringResult.restype = ctypes.c_void_p
tcl.Tcl_FindExecutable(None)
one = ctypes.c_void_p(tcl.Tcl_CreateInterp())
def ask(script):
    code = tcl.Tcl_Eval(one, script.encode())
    answer = ctypes.string_at(tcl.Tcl_GetStringResult(one)).decode()
    if code: sys.exit(answer)
    return answer
def quoted(text):
    return "{" + text.replace("{", "").replace("}", "") + "}"
if tcl.Tcl_Init(one) or tk.Tk_Init(one):
    sys.exit(ctypes.string_at(tcl.Tcl_GetStringResult(one)).decode())
ask("wm withdraw .; event delete <<LineStart>> <Control-Key-a>; event add <<SelectAll>> <Control-Key-a>")
ask("after 300 {foreach window [winfo children .] {raise $window}}")  # else it can hide behind the program
first = asked.get("--filename", "")
folder, _, name = first.rpartition("/")
kind = "tk_chooseDirectory" if "--directory" in asked else "tk_getSaveFile" if "--save" in asked else "tk_getOpenFile"
extra = f" -initialfile {quoted(name)}" if name and "--save" in asked else ""
chosen = ask(f"{kind} -title {quoted(asked.get('--title') or 'File')} -initialdir {quoted(folder or '/home/person/work')}{extra}")
if not chosen: sys.exit(1)
print(chosen)
PY
  chmod +x ~/bin/zenity; export PATH=~/bin:$PATH
}
start() { # a fresh start: quit it, delete what it remembers, and start it as if for the first time
  pkill -x texturecraft; pkill -x zenity; sleep 2; rm -rf ~/.local/share/texturecraft ~/.config/texturecraft ~/Documents/TextureCraft
  window_for_files; mkdir -p ~/work/projects
  app ~/squashfs-root/AppRun; sleep 6; steady 30
}
file() { # type a name into that window: file in/robot.glb
  local i; for i in $(seq 40); do sleep 0.5; [[ "$(windows)" == *File* ]] && break; done
  [[ "$(windows)" == *File* ]] || { echo "no file window for $1"; return 1; }
  sleep 1; front File; key ctrl+a; say "/home/person/work/$1"
  for i in 1 2 3 4; do key Return; sleep 1; [[ "$(windows)" == *File* ]] || break; done    # a folder is entered first and then taken
  sleep 1; steady "${2:-60}"
}
new() { key ctrl+n; sleep 1.5; steady 10; click 983 167; file "in/$1"; click 1021 913; sleep 3; steady 60; key F2; sleep 1; steady 10; }   # New Project, 1024 points. F2 is the 3D view alone
load() { key ctrl+o; file "projects/$1" 120; sleep 2; steady 60; key F2; sleep 1; steady 10; }
save() { click 43 32; sleep 0.7; click 82 262; file "projects/$1" 120; sleep 2; steady 60; made ~/work/projects/"$1"; }   # File, Save As
front_view() { xdotool keydown alt keydown shift; drag 500 800 540 800; xdotool keyup shift keyup alt; sleep 1; steady 10; }     # Alt+Shift snaps to the next quarter turn
turn() { drag 1221 148 $((1221 + $1)) $((148 + ${2:-0})); sleep 0.5; at 1000 860; sleep 0.7; steady 10; }                       # the round arrow in the corner. 196 to the side is a quarter turn
all() { click 69 153; sleep 0.7; click 86 445; sleep 1.5; steady 10; }                         # the shelf: every kind of thing
find_() { click 170 123; key ctrl+a; key BackSpace; say "$1"; sleep 1.5; steady 10; }          # the shelf: look for a word
brushes() { click 170 123; key ctrl+a; key BackSpace; all; click 69 153; sleep 0.7; click 86 296; sleep 1.5; steady 10; }       # the shelf: only brushes
number() { twice "$1" "$2"; key ctrl+a; say "$3"; key Return; sleep 0.7; steady 20; }          # type over the number at that place
colour() { click "$1" "$2"; sleep 1.5; steady 5; click 1110 808; key ctrl+a; say "$3"; key Return; sleep 1; click 1223 591; sleep 1; steady 20; }   # open the colour at that place and type it
along() { # drag through many points: along x y x y ...
  at "$1" "$2"; xdotool mousedown 1; sleep 0.15
  local x=$1 y=$2 i; shift 2
  while [ $# -gt 1 ]; do
    for i in 1 2 3 4 5 6 7 8; do xdotool mousemove $((x + ($1 - x) * i / 8)) $((y + ($2 - y) * i / 8)); sleep 0.03; done
    x=$1; y=$2; shift 2
  done
  sleep 0.2; xdotool mouseup 1; sleep 1; steady 10
}
textures() { # export the textures: textures folder template. 360 is every channel in a file, 449 glTF, 565 the baked maps, 785 Unreal Engine
  rm -rf ~/work/out/"$1"; mkdir -p ~/work/out/"$1"
  key ctrl+shift+e; sleep 2; steady 10; click 294 190; sleep 1; click 970 311; sleep 1; click 740 "${2:-360}"; sleep 1
  click 1225 275; file "out/$1"                # the folder can only be chosen, typing into the field does nothing
  [ -z "$3" ] || shot "$3"
  click 1280 878; sleep 3; steady 300; click 1033 878; sleep 1; steady 10
  made ~/work/out/"$1"/mesh_{rubber,steel,tin}_
}
model() { click 43 32; sleep 0.7; click 95 411; sleep 1.5; steady 5; click 996 603; file "out/$1"; sleep 1; steady 30; made ~/work/out/"$1"; }   # File, Export Mesh

dress() { # three materials that come with it, dropped on the parts of the robot from the front
  all; find_ "Car Paint"; drag 87 205 767 500; sleep 2; steady 60
  find_ "Steel Brushed"; drag 87 205 715 730; sleep 2; steady 60
  find_ "Plastic Tex"; drag 87 205 720 830; sleep 2; steady 60; click 1294 173; sleep 1; steady 5
}

open_() {
  new robot.glb; key F1; sleep 1; steady 10; shot open; model size-of-glb.glb        # F1 shows the UV map beside it
  new robot.fbx; key F1; sleep 1; steady 10; shot open-fbx; model size-of-fbx.glb
  new robot-bare.glb; key F1; sleep 1; steady 10; shot open-bare                     # it makes a UV map without asking
  model open-bare.glb
}
bake() {
  new robot.glb; key F8; sleep 2; steady 10
  click 385 177; sleep 1; click 333 357; sleep 1          # 1024 points
  click 470 225; sleep 1; click 378 285; sleep 1          # four samples for each point
  click 629 395; file in/robot-fine.glb                   # the fine robot
  wheel 470 650 down 20; sleep 1; steady 5
  number 632 439 0.02                                     # look for detail twice as far out, else the rivets stay red: "matching error"
  shot bake-settings
  click 1051 944; sleep 5; steady 400; click 1166 944; sleep 2; steady 30      # Bake, then back to painting
  textures bake 565
  save baked.tcraft
  key F2; sleep 1; wheel 760 480 up 3; sleep 1; steady 10; shot bake
}
material() {
  load baked.tcraft; front_view; drag 1400 489 1400 440; sleep 1; steady 5
  dress
  shot material-first
  click 1294 173; sleep 1; click 1420 341; sleep 1; steady 5; click 1433 486; sleep 1       # the paint: Material, Channels, Base color
  click 1489 612; sleep 1; click 1528 789; sleep 1; steady 5
  colour 1428 901 1B7E86; colour 1428 929 239099          # from red to a green blue
  shot material-paint
  click 1305 143; sleep 1; click 1420 341; sleep 1; steady 5; click 1278 486; sleep 1; number 1498 626 3    # the rubber: Fill, Tiling, a finer grain
  textures material
  save material.tcraft
  click 1519 553; sleep 1; turn 70; shot material          # the eye hides the frame of the pattern
}
strokes() { # give the pen its lines and wait until it has drawn them all
  local lines; lines=$(cat); printf '%s\n\n' "$lines" | pen; sleep $(( $(wc -l <<<"$lines") / 50 + 1 )); steady 20
}
even() { # one stroke, pressed harder and harder on the way: even x1 y1 x2 y2 from to
  awk -v x="$1" -v y="$2" -v X="$3" -v Y="$4" -v p="$5" -v P="$6" 'BEGIN { for (i = 0; i <= 120; i++) printf "%d %d %.3f\n", x + (X - x) * i / 120, y + (Y - y) * i / 120, p + (P - p) * i / 120 }' | strokes
}
petals() { # petals x y long how-many press: light at both ends, hard in the middle
  awk -v x="$1" -v y="$2" -v long="$3" -v many="$4" -v press="$5" 'BEGIN { for (n = 0; n < many; n++) { a = 6.2832 * n / many - 1.5708; for (i = 0; i <= 24; i++) { r = 10 + (long - 10) * i / 24
    printf "%d %d %.3f\n", x + r * cos(a), y + r * sin(a), press * (0.25 + 0.75 * sin(3.1416 * (i / 24) ^ 1.6)) } print "" } }' | strokes
}
curve() { # one bent stroke through three points: curve x1 y1 x2 y2 x3 y3 from middle to (how hard)
  awk -v a="$1" -v b="$2" -v c="$3" -v d="$4" -v e="$5" -v f="$6" -v p="$7" -v q="$8" -v s="$9" 'BEGIN { for (i = 0; i <= 90; i++) { t = i / 90; u = 1 - t
    printf "%d %d %.3f\n", u * u * a + 2 * t * u * c + t * t * e, u * u * b + 2 * t * u * d + t * t * f, u * u * p + 2 * t * u * q + t * t * s } }' | strokes
}
ink() { colour 1380 664 "$1"; number 1497 821 "$2"; number 1497 951 "$3"; }   # ink colour roughness height, for the brush in the hand

paint() {
  new robot.glb; front_view; drag 1400 489 1400 440; sleep 1; steady 5; click 1294 173; sleep 1
  click 817 113; sleep 1; click 798 235; sleep 1; steady 10           # show the plain base colour
  click 1505 486; sleep 1; wheel 1400 850 down 20; sleep 1; steady 5; ink FF0000 0.3 0
  click 1286 486; sleep 1; wheel 1400 850 up 20; sleep 1; steady 5    # the brush: its size follows the pen without asking
  brushes; click 155 205; sleep 1                                     # Basic hard, a crisp edge
  even 672 512 870 512 0.05 1; at 1000 860; steady 10; shot paint-pressure
  key ctrl+z; sleep 1; steady 10; click 817 113; sleep 1; click 790 161; sleep 1; steady 10
  dress                                                               # something to paint on
  click 1420 393; sleep 1; click 1529 291; sleep 1; click 1420 341; sleep 1; steady 10      # throw the empty first layer away, so that the paint is the lowest
  click 1433 486; sleep 1; click 1489 612; sleep 1; click 1528 789; sleep 1; steady 5; colour 1428 901 0F3D5C; colour 1428 929 1B6A94
  click 1294 173; sleep 1; click 1420 341; sleep 1; click 1421 291; sleep 1; steady 10      # a layer to paint on, above the paint
  click 22 103; sleep 1; brushes; click 155 205; sleep 1; click 1505 486; sleep 1; wheel 1400 850 down 20; sleep 1; steady 5
  ink 6FB765 0.6 0.15; curve 768 500 780 560 762 612 0.35 0.25 0.35             # the stem and two leaves
  curve 772 575 800 545 822 552 0.1 1 0.05; curve 770 585 740 560 716 568 0.1 1 0.05
  ink FFF0D0 0.7 0.3; petals 768 480 50 9 0.75                                  # nine petals
  ink F2A21D 0.15 0.6; even 768 478 768 482 0.8 1
  turn 100; drag 1221 183 1221 360; sleep 1; wheel 767 600 up 5; sleep 1; steady 10         # the head from close by, the seam of the UV map in the middle
  ink F2A21D 0.35 0.3; curve 548 338 767 286 986 338 0.38 0.38 0.38             # one stroke over it
  at 1000 960; steady 10; shot paint-seam
  wheel 767 600 down 4; turn -60; at 1000 960; steady 10; shot paint
  textures paint
  save paint.tcraft
}
dirt() { # a brown layer on the material of that row, with a mask that finds the hollows: dirt row coverage
  click 1294 "$1"; sleep 1; click 1420 341; sleep 1; click 1447 291; sleep 1.5; steady 10      # a fill layer on top
  click 1433 486; sleep 1; steady 5; colour 1380 733 3A2A1C; number 1498 890 0.9               # brown and dull
  all; find_ "Dirt in"; drag 87 205 1420 341; sleep 2; steady 60                                    # Dirt in Cavities, a smart mask
  click 1351 354; sleep 1; steady 5; click 1400 382; sleep 1; steady 10
  click 1523 894; sleep 1; number 1523 693 "$2"; number 1523 739 0.1; number 1523 858 0.2      # from three sides, so that no seam shows. Then how much, how sharp, and also a little on the edges
  click 1351 354; sleep 1; steady 5                                                            # fold it up again
}
wear() {
  load material.tcraft; front_view; drag 1400 489 1400 440; sleep 1; steady 5
  all; find_ "Steel"; drag 87 205 767 500; sleep 2; steady 60           # bare steel over the paint
  find_ "Edges"; drag 87 205 1420 341; sleep 2; steady 60               # Edges Chipped, a smart mask: only where the baked maps have an edge
  click 1351 354; sleep 1; steady 5; click 1400 382; sleep 1; steady 10
  number 1523 693 0.78; number 1523 785 0.4                             # a little more, and less even
  click 1351 354; sleep 1; click 1339 341; sleep 1; steady 5            # the mask itself, to paint on it
  brushes; click 87 436; sleep 1; steady 5; number 1504 715 14          # Grunge, larger. One worn spot by hand
  along 850 430 866 452 846 470 870 490 852 505
  click 155 280; sleep 1; steady 5; number 1504 715 14; along 840 425 862 460 838 480 864 520        # Chips around it
  at 1000 860; steady 20; shot wear-hand
  dirt 203 0.72; dirt 143 0.55; dirt 173 0.73                           # steel, rubber, tin
  save wear.tcraft; textures wear
  wheel 767 480 up 2; turn 70
  click 1351 354; sleep 1; steady 5; click 1400 382; sleep 1; at 1000 960; steady 20; shot wear           # with the settings that find the dirt
  number 1523 693 0.84; click 1351 354; sleep 1; steady 5               # more dirt
  drag 1400 440 1400 560; sleep 1; click 1351 406; sleep 1; steady 5; click 1400 464; sleep 1; drag 1400 560 1400 440; sleep 1; steady 5
  number 1523 693 0.9; number 1523 785 0.5; at 1000 960; steady 20; shot wear-more                        # and more bare steel
  textures wear-more
}
size() { local y; for y in 143 173 203; do click 1420 $y; sleep 1; steady 5; click 1395 $((y + ${1:-179})); sleep 2; steady 300; done; }   # all three materials to 4096 points. 89 is 1024
later() {
  load paint.tcraft; save later.tcraft; key ctrl+F4; sleep 2; steady 20; shot later-closed
  load later.tcraft; front_view; drag 1400 489 1400 440; sleep 1; steady 5
  click 1294 173; sleep 1; click 1420 393; sleep 1; steady 5; click 1433 486; sleep 1; steady 5      # Car Paint, the lowest layer
  click 1489 612; sleep 1; click 1528 789; sleep 1; steady 5; colour 1428 901 5C1020; colour 1428 929 A3283C
  textures later-1024
  size; textures later-4096
  click 1420 341; sleep 1; turn 40; at 1000 960; steady 60; shot later
}
bring() { click 267 957; sleep 1; local f; for f in "$@"; do click 879 327; file "$f"; done; click 1020 735; sleep 2; steady 60; }      # the plus below the shelf: import pictures
sign() {
  new robot.glb; front_view; bring in/sign.png; drag 1400 489 1400 440; sleep 1; steady 5
  dress
  click 1294 173; sleep 1; wheel 767 480 up 3; sleep 1; steady 10
  find_ sign; drag 87 205 766 770; sleep 1.5; click 804 583; sleep 2; steady 60    # drop it on the belly, and take "Base color" from the list
  drag 958 578 852 684; sleep 1; steady 20; shot sign-first                        # the corner of its frame makes it smaller
  drag 826 770 846 770; sleep 1; steady 10                                         # the red arrow moves it to the side
  drag 846 830 860 811; sleep 1; steady 10                                         # the ring turns it
  at 1000 960; steady 10; shot sign-turned
  drag 846 664 838 678; sleep 1; steady 10                                         # and once more a little smaller
  turn 40; at 1000 960; steady 10; shot sign
  textures sign
  save sign.tcraft
}
line() {
  new robot.glb; front_view; drag 1400 489 1400 440; sleep 1; steady 5; dress
  click 1420 341; sleep 1; click 1421 291; sleep 1; steady 10; brushes; click 155 205; sleep 1      # a layer, and Basic hard
  click 22 166; sleep 1; steady 5; click 1433 486; sleep 1; wheel 1400 850 down 20; sleep 1; steady 5; ink F4E9CF 0.3 0     # the path tool
  local i; for i in 1 2 3 4 5 6 7 8; do click 767 303; sleep 0.7; turn -98; done    # a point, an eighth of a turn, a point
  click 767 303; sleep 1                                                            # the first point again closes the ring
  turn -147; at 1000 960; steady 30; shot line-gap                                  # the stripe has a gap on both sides
  click 767 303; sleep 1; steady 20; turn 294; click 767 303; sleep 1               # a click on the line adds a point there, and closes the gap
  at 1000 960; steady 30; shot line-first
  key Return; sleep 1; steady 30; click 1420 423; sleep 1; steady 10                # done, and off to another layer
  click 1311 353; sleep 1; click 1400 382; sleep 1; steady 5; click 1283 686; sleep 1; steady 10    # later: open the layer, and take the path in it again
  drag 767 303 767 345; sleep 2; at 1000 960; steady 60; shot line                  # one point lower, the stripe follows
  textures line; save line.tcraft
}
unpack() { # NOT in the program: it opens robot-old.glb without the texture that is in it (issue 294). This copies the three pictures out of the file, unchanged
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
wrap() { # one of the pictures as the colour of a material: wrap row place-in-the-shelf metal roughness
  click 1294 "$1"; sleep 1; click 1447 291; sleep 1.5; steady 10; click 1433 486; sleep 1; steady 5     # a fill layer, its Material
  drag "$2" 205 1272 702; sleep 2; steady 60                                                            # drop it on Base color
  number 1498 786 "$3"; number 1498 863 "$4"
}
source_() { at "$1" "$2"; xdotool keydown v; sleep 0.3; xdotool click 1; sleep 0.3; xdotool keyup v; sleep 1; }    # V and a click: copy from here
mend() {
  new robot-old.glb; front_view; shot mend-opened                       # grey: the texture is not there
  unpack; bring old/robot-old-rubber.png old/robot-old-steel.png old/robot-old-tin.png
  drag 1400 489 1400 440; sleep 1; steady 5; all; find_ robot-old
  wrap 143 87 0 0.8; wrap 203 155 1 0.35; wrap 173 223 0 0.45; shot mend-before; textures mend-before
  click 1421 291; sleep 1; steady 10; click 22 289; sleep 1; brushes; click 223 205; sleep 1; steady 5  # a layer on top, the clone tool, Basic soft
  source_ 700 490; along 700 530 650 547 700 530 766 507 830 485 885 466                                # copy from a little higher, along the scratch
  along 700 530 650 547 700 530 766 507 830 485 885 466
  wheel 767 480 up 5; turn -60; source_ 1004 215                                                        # the scratch goes on over the bevelled edge
  for i in 1 2 3 4; do along 1006 316 1006 312 1006 320 1006 316; done
  at 1100 960; steady 20; shot mend-edge
  key f; sleep 1; front_view; at 1000 960; steady 20; shot mend
  textures mend; save mend.tcraft
}

export_() {
  load wear.tcraft; front_view; size                                    # 4096 points
  wheel 767 480 up 2; turn 70; at 1000 960; steady 120; shot export-robot
  textures export-unreal 785 export; textures export-gltf 449 export-gltf
  model export.glb                                                      # the robot with its textures in one file
}
