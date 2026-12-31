# The ten jobs in Godot 4.8. Everything belongs to one project, a small game called Three Cogs.
G=~/three-cogs

# What a person does all the time in Godot's window
still() { # wait until the screen has stayed the same for a third of a second, for at most four seconds. Where a robot moves in the middle all the time, only the right side counts after a while
  local a="" b same=0 n=0 part=1600x1000+0+0 end=$((SECONDS + ${1:-4})); sleep "${SLOW:-0.15}"
  while [ $same -lt 3 ] && [ $SECONDS -lt $end ]; do
    n=$((n + 1)); [ $n -lt 7 ] || part=440x1000+1160+0
    b=$(import -window root -crop $part rgb:- | md5sum); [ "$a" = "$b" ] && same=$((same + 1)) || same=0; a=$b; sleep 0.08
  done
}
click() { at $(($1 - 5)) "$2"; at "$1" "$2"; xdotool click "${3:-1}"; sleep 0.4; } # Godot only knows what lies under the mouse when it moves
open() { # find a file of the project by its name and open it. The line that you clicked gets lighter
  local try; for try in 1 2 3; do
    twice 120 762; key ctrl+a; say "$1"; still; at 90 "${2:-875}"; twice 100 "${2:-875}"; still
    [ "$(import -window root -crop "1x1+272+${2:-875}" -format '%[fx:mean>0.2]' info:)" = 1 ] || continue
    case $1 in *.tscn) ! came "$1" 60 || return 0 ;; *) return 0 ;; esac                # for a scene, its name also has to be in the title of the window
  done
  echo "Can't open $1."; exit 1
}
search() { # search 1340 142 1180 340 mesh: type this into a field that filters a list, and look whether it is there now. The field starts at 1180 and is 340 wide
  local try; for try in 1 2 3 4 5 6 7 8 9 10; do
    click "$1" "$2"; key ctrl+a BackSpace; bright "$3" "$2" "$4" 0 || { still; continue; }
    [ -n "$5" ] || { still; return; }; say "$5"; still; ! bright "$3" "$2" "$4" 1 || return 0
  done
  echo "Can't search for \"$5\"."; exit 1
}
bright() { # is there bright text in this field? The grey hint in an empty one is darker
  local end=$((SECONDS + 3)); while [ $SECONDS -lt $end ]; do
    [ "$(import -window root -crop "$3x16+$1+$(($2 - 8))" -format '%[fx:maxima>0.6]' info:)" != "$4" ] || return 0
    xdotool mousemove_relative 1 0; sleep 0.05; xdotool mousemove_relative -- -1 0; sleep 0.05
  done
  return 1
}
only() { only=$1; search 1340 142 1180 340 "$1"; }                       # in the Inspector, show only the settings with this in their name
marked() { # marked x y width height: is there a field with marked text in this part of the screen? What you type then replaces it
  local end=$((SECONDS + 2)); while [ $SECONDS -lt $end ]; do
    [ "$(import -window root -crop "$3x$4+$1+$2" +repage png:- | convert - -fill black +opaque '#335077' -fill white -opaque '#335077' -format '%[fx:mean*w*h>40]' info:)" = 1 ] && return 0
    xdotool mousemove_relative 1 0; sleep 0.1; xdotool mousemove_relative -- -1 0; sleep 0.1
  done
  return 1
}
edit() { # click a number, and look whether it is marked now. The first click in a new panel sometimes gets lost
  local try; for try in 1 2 3 4 5 6 7 8 9 10; do click "$1" "$2"; ! marked $(($1 - 100)) $(($2 - 12)) 210 24 || return 0; done
  echo "The field at $1 $2 doesn't open."; exit 1
}
put() { edit "$1" "$2"; say "$3"; key Return; still; }                             # type a value into a field
colour() { click "$1" "$2"; still; key ctrl+a; say "$3"; key Return; key Escape; still; }
came() { # came "Create New Node" 30: is this window in front within three seconds?
  local i; for i in $(seq "$2"); do case $(xdotool getactivewindow getwindowname 2>/dev/null) in *"$1"*) still; return 0 ;; esac; sleep 0.1; done; return 1
}
wait_for() { came "$1" 150 || { echo "The window $1 didn't come."; exit 1; }; }
load() { local try; for try in 1 2 3; do click "$1" "$2"; ! came Select 25 || break; only "$only"; done; wait_for Select; say "$3"; still; key Return; wait_for "Godot Engine"; } # the folder with the lightning: find a file by its name
new() { # the arrow next to a setting: make something new for it. The menu has a field to search in, with a blue edge while it's open
  local top try; for try in 1 2 3; do
    click "$1" "$2"; still
    if [ -n "$3" ]; then
      say "$3"; still
      top=$(import -window root -crop "1x220+$(($1 - 60))+$2" +repage -depth 8 txt:- | tr '(,)' '   ' | awk '/^0/ && $5 - $3 > 60 { print $2; exit }')
      click "$(($1 - 80))" "$(($2 + ${top%:} + 47))"
    else click "$(($1 - 80))" "$(($2 + $4))"; fi                                       # a short menu without that field: how far down is the entry?
    still; [ "$1" -gt 1570 ] || return 0; ! unfolded "$2" || return 0
    key Escape; still; only "$only"; sleep 2                                         # the click got lost
  done
  echo "Nothing new at $1 $2."; exit 1
}
unfolded() { # something new shows its own settings at once, and the line above them gets blue
  local end=$((SECONDS + 3)); while [ $SECONDS -lt $end ]; do [ "$(import -window root -crop "1x1+1340+$1" -format '%[fx:mean.b-mean.r>0.2]' info:)" = 0 ] || return 0; sleep 0.1; done; return 1
}
save_it() { click 1546 109; sleep 0.5; }                                             # the disk above the Inspector saves the file that is open there

material() { # material steel c3c6ca 1 0.25: colour, metal, roughness
  open "$1.tres"
  only albedo; colour 1487 397 "$2"; only metallic; put 1480 342 "$3"; only roughness; put 1480 342 "$4"
}
name() { # give the selected node a name
  local try; for try in 1 2 3 4 5 6 7 8 9 10; do key F2; marked 0 130 288 530 && { say "$1"; key Return; still; return; }; click 41 75; still; done
  echo "Can't give the name $1."; exit 1
}
tick() { # turn a check box on, and look whether it is blue now. The first click of a new panel sometimes gets lost
  local try blue; for try in 1 2 3; do
    at $(($1 - 9)) "$2"; at "$1" "$2"; sleep 0.3; click "$1" "$2"; still; xdotool mousemove_relative 1 1; still
    blue=$(import -window root -crop 14x14+$(($1 - 7))+$(($2 - 7)) -format '%[fx:mean.b-mean.r>0.15]' info:); [ "$blue" = 0 ] || return 0
  done
  echo "The box at $1 $2 stays empty."; exit 1
}
add() { # add Node3D Hips: a new node below the one that is selected
  click 41 75; key ctrl+a; wait_for "Create New Node"; say "$1"; still; key Return; wait_for "Godot Engine"; [ -z "${2:-}" ] || name "$2"
}
three() { # three numbers next to each other. Click each one: when you go on with the Tab key, the first letters can get lost, and 1.15 becomes 5
  local n=0 number; for number in "$3" "$4" "$5"; do edit $(($1 + 136 * n)) "$2"; say "$number"; key Return; sleep 0.2; n=$((n + 1)); done; still
  case $only in position|size) echo "$only $3 $4 $5" >> ~/typed.txt ;; esac          # check.py looks whether they are all there
}
row() { echo $((126 + 24 * $1)); }                                                   # where the first, second … line of the list of nodes is
reds() { # reds 1184 190 16: how far down are the red things in this narrow strip of the screen?
  local all end=$((SECONDS + 5)); while [ $SECONDS -lt $end ]; do
    all=$(import -window root -crop "$3x600+$1+$2" +repage -depth 8 txt:- | tr '(,):' '    ' | awk -v top="$2" '/^[0-9]/ && $3 > $4 + 45 && $3 > 100 { if ($2 > last + 4 || !last) print $2 + top; last = $2 }'); [ -z "$all" ] || { echo "$all"; return; }; sleep 0.2
  done
}
line_of() { echo $(($(reds 1172 190 28 | tail -1) + 4)); }                          # the row with a red x. It depends on the kind of node, and a camera has a picture above it
place() { only position; three 1220 "$(line_of)" "$@"; }                             # x, y and z in metres
twin() { click 41 75; key ctrl+d; still; name "$1"; }                                         # copy the selected node
find_node() { search 145 109 80 105 "$1"; }  # show only the nodes with this in their name
lit_rows() { # how far down are the rows of the list of nodes that are selected?
  import -window root -crop 1x540+214+136 +repage -depth 8 txt:- | tr '(,):' '    ' | awk '/^[0-9]/ { if ($3 > 60 && $3 < 100 && $3 == $4) n++; else { if (n > 15) print $2 + 126; n = 0 } }'
}
pick() { # and take the first of them, or another. What was selected before stays selected while the search hides it. So let that be the first node of all, and take it back afterwards
  click 80 150; find_node "$1"; click 130 "$(row "${2:-1}")"; still; find_node ""
  [ "$(lit_rows | wc -l)" -lt 2 ] || { xdotool keydown ctrl; click 205 150; xdotool keyup ctrl; still; }
  click 41 75 # out of the search field, or it would get the next keys
}
group() { # group head 1 16 Head 0 -1.42 0: cut out the nodes on lines 1 to 16, paste them below Head, and put them back where they were
  find_node "$1"; click 130 "$(row "$2")"; [ "$2" = "$3" ] || { xdotool keydown shift; click 130 "$(row "$3")"; xdotool keyup shift; }
  key ctrl+x; still; pick "$4"; key ctrl+v; still; place "$5" "$6" "$7"
}
called() { # give the file its name in the window that asks for it. An older one is replaced
  local try; wait_for "$1"; key ctrl+a; say "$2"; still; for try in 1 2 3; do key Return; ! came "Please Confirm" 6 || key Return; ! came "Godot Engine" 30 || break; done; wait_for "Godot Engine"; sleep 0.5
}
save_as() { key ctrl+s; called "Save Scene As" "$1"; }
new_file() { # new_file StandardMaterial3D planks.tres: a new file in the project's own folder. It opens in the Inspector
  twice 120 762; key ctrl+a; say robot.obj; still; click 85 827 3; still; key Down Return; still; key Down Down Down Return
  wait_for "Create New Resource"; say "$1"; still; key Return; called "Save Resource As" "$2"
}
surface() { # surface planks.tres weathered_brown_planks 0.5: a material from a picture of the surface, its relief and, if there is one, its roughness
  new_file StandardMaterial3D "$1"
  only albedo; load 1549 428 "$2_diff"
  [ -z "${4:-}" ] || { only roughness; load 1549 373 "$2_rough"; }
  only normal; tick 1559 316; only normal; load 1549 373 "$2_nor"
  only uv1; put 1220 371 "$3"; tick 1397 463; save_it
}
words() { import -window root -crop "340x16+$(($1 - 230))+$(($2 - 8))" +repage png:- | convert - -threshold 50% rgb:- | md5sum; }
choose() { # the third entry of a menu: choose x y 3. Look whether the words in the field are other ones now. The first click after some changes gets lost
  local before try; for try in 1 2 3; do
    at 1200 20; still; before=$(words "$1" "$2"); click "$1" "$2"; still; click "$(($1 - 40))" "$(($2 + 36 + 23 * ($3 - 1)))"; still
    at 1200 20; still; [ "$(words "$1" "$2")" = "$before" ] || return 0
  done
  echo "The menu at $1 $2 stays as it is."; exit 1
}
bring() { [ -n "$(find $G -name "$1*" -not -path "*/.godot/*")" ] || { echo "There is no $1."; exit 1; }; click 41 75; key ctrl+shift+a; wait_for "Select Scene"; say "$1"; still; key Return; wait_for "Godot Engine"; [ -z "${2:-}" ] || name "$2"; } # put another scene or a model below the selected node
menu_of() { # menu_of 173 233: right-click at this height in the list of nodes, and choose what stands so far above the menu's lower end. The menu is longer or shorter, but its last part stays the same
  local high w; click 100 "$1" 3; still
  high=$(for w in $(xdotool search --onlyvisible --name ""); do xdotool getwindowgeometry --shell "$w" | tr '\n' ' '; echo; done | sed -n "s/.* X=100 Y=$1 .*HEIGHT=\([0-9]*\).*/\1/p")
  click 250 $(($1 + high - $2)); still
}
make_local() { menu_of 173 233; }                                                    # a model that was brought in, on the second line of the list, becomes ordinary nodes
editable() { pick "$1"; find_node "$1"; menu_of 150 209; find_node ""; click 41 75; } # show what is inside of another scene, to change it only here
new_scene() { click 41 75; key ctrl+n; still; click 153 210; still; name "$1"; }            # an empty 3D scene
give() { # give night.tres 1487 210: drag a file from the list of files to a setting
  twice 120 762; key ctrl+a; say "$1"; still; at 100 "${4:-851}"; xdotool mousedown 1; sleep 0.3; at 130 "$((${4:-851} - 9))"; at "$(($2 - 30))" "$3"; sleep 0.3; at "$2" "$3"; sleep 0.4; xdotool mouseup 1; still
}
turn() { only rotation; three 1220 "$(line_of)" "$@"; }                              # degrees around x, y and z
no_shadow() { only "cast shadow"; choose 1487 273 1; }
lit() { only light; colour 1487 273 "$1"; put 1480 303 "$2"; }                       # a light's colour and strength
small_picture() { # a moment after its name, a small picture of the shape appears too, and pushes all that is below it 35 points down
  local end=$((SECONDS + 10)); until [ "$(import -window root -crop 1x1+1410+262 -format '%[fx:mean<0.15]' info:)" = 1 ]; do
    [ $SECONDS -lt $end ] || { echo "No picture of the shape."; exit 1; }; sleep 0.1; done; still
}
shape() { only mesh; small_picture; new 1576 235 "$1"; sleep 0.5; small_picture; }     # Godot starts with a block. Take another shape instead
cylinder() { # cylinder Ground 3 2.6 0.5 grass.tres: a new shape with its radius at the top and the bottom, its height and its material
  add MeshInstance3D "$1"; shape cylinder; put 1470 463 "$2"; put 1470 494 "$3"; put 1470 525 "$4"; load 1541 710 "$5"
}
box() { # box Crate 0.6 0.5 0.6 planks.tres: a new block with its size and material. Godot already makes one when you ask for a shape
  add MeshInstance3D "$1"; only mesh; small_picture; click 1470 230; still; three 1210 492 "$2" "$3" "$4"; load 1538 645 "$5"
}
ball() { # ball Spark 0.03 flame.tres: a sphere with its radius and material
  add MeshInstance3D "$1"; shape sphere; put 1470 463 "$2"; put 1470 494 "$(python3 -c "print(2 * $2)")"; load 1541 649 "$3"
}
new_move() { # new_move round 4: a new animation for the selected AnimationPlayer. It lasts so many seconds and then starts again, unless a third word says once
  click 597 712; still; key Down Return; wait_for "Create New Animation"; key ctrl+a; say "$1"; key Return; wait_for "Godot Engine"
  put 1053 745 "$2"; [ -n "${3:-}" ] || { click 1117 745; still; }; put 697 938 0.0125
}
spin() { click "$1" "$2"; key ctrl+a; say "$3"; key Return; still; }                 # a number with two small arrows. It isn't marked when you click it
when() { spin 467 707 "$1"; }                                                        # go to this second of the animation
key_here() { at 1570 "$1"; at 1575 "$1"; xdotool keydown shift; xdotool click 1; xdotool keyup shift; still; } # the key next to a setting: from here on it has this value
by_hand() { # lines of "Leg_L 0.35 rotation 12 0 0": at that moment of the animation, that part of the robot has these three numbers. At the end of an animation that starts again, Godot shows the numbers of its beginning: by_hand 6.3 types them all there
  local node moment kind x y z last="" now="" down; declare -A is; while read -r node moment kind x y z; do
    [ "$node" = "$last" ] || { pick "$node"; only transform; last=$node; now=""; is=(); }
    [ "$moment" = "$now" ] || { click 467 707; xdotool key ctrl+a; xdotool type --delay 12 "$moment"; xdotool key Return; sleep 0.3; now=$moment; [ "$moment" != "${1:-}" ] || is=(); }
    case $kind in position) down=267 ;; rotation) down=327 ;; scale) down=387 ;; esac
    [ "$x" = "${is[$kind-x]:-}" ] || fill 1220 $down "$x"; [ "$y" = "${is[$kind-y]:-}" ] || fill 1355 $down "$y"; [ "$z" = "${is[$kind-z]:-}" ] || fill 1492 $down "$z"
    is[$kind-x]=$x; is[$kind-y]=$y; is[$kind-z]=$z
    at 1570 $((down - 28)); at 1575 $((down - 28)); xdotool keydown shift; xdotool click 1; xdotool keyup shift; sleep 0.25
  done
}
fill() { edit "$1" "$2"; xdotool type --delay 20 -- "$3"; xdotool key Return; sleep 0.25; }
move_here() { # move_here 300 800 3: put the third of the animations at this point of a graph. The menu for it opens there, sometimes only with the right mouse button: 3
  click "$1" "$2" "${4:-1}"; still; click $(($1 + 60)) $(($2 + 18)); still; click $(($1 + 240)) $(($2 + 20 + 23 * ($3 - 1))); still
}
node_for() { # node_for 1470 211 AnimationPlayer: this setting wants another node. Choose it from the list
  click "$1" "$2"; wait_for "Select a Node"; from_list "$3"
}
from_list() { # a list of nodes is open. Choose the one with this name. Where it is the same as last time, its line is lit already, and has to be clicked
  local WINDOW X Y WIDTH HEIGHT SCREEN; say "$1"; still; key Down Return; ! came "Godot Engine" 20 || return 0
  eval "$(xdotool getactivewindow getwindowgeometry --shell)"; click $((X + 60)) $((Y + 57 + $(import -window root -crop "1x500+$((X + 330))+$((Y + 57))" +repage -depth 8 txt:- | tr '(,):' '    ' | awk '/^[0-9]/ && $3 > 60 && $3 < 100 { print $2 + 8; exit }'))); still; key Return; wait_for "Godot Engine"
}
script() { # script walker.gd: give the selected node a new script, and type into Godot's own editor what comes in. Then look whether it is right. The scene has to be saved already
  local text line rest deep now=0; text=$(cat)
  click 238 109; wait_for "Attach Node Script"; key ctrl+a; say "res://$1"; key Return; wait_for "Godot Engine"; sleep 1
  click 900 500; key ctrl+a BackSpace
  while IFS= read -r line; do # the editor begins a new line as far in as the last one, and one step further after a colon
    rest=${line#"${line%%[!$'\t']*}"}; deep=$((${#line} - ${#rest}))
    while [ $now -gt $deep ]; do key BackSpace; now=$((now - 1)); done
    while [ $now -lt $deep ]; do key Tab; now=$((now + 1)); done
    xdotool type --delay 25 -- "$rest"; sleep 0.2; key Escape Return; case $rest in *:) now=$((deep + 1)) ;; *) now=$deep ;; esac
  done <<< "$text"
  key ctrl+s; still; sleep 0.5; click "${TAB:-678}" 39; still
  diff -Z <(cat -s "$G/$1" | sed '/^\s*$/d') <(sed '/^\s*$/d' <<< "$text") || { echo "$1 has a mistake."; exit 1; }
}
watch() { # for measuring: a script that writes down, sixty times a second, where the robots, the camera and all loose things are. The scene has to be saved already
  add Node Watch; script watch.gd <<'E'
extends Node

@onready var book := FileAccess.open("/home/person/work/out/%s.txt" % get_parent().name, FileAccess.WRITE)

func _physics_process(_delta: float) -> void:
	for part: Node3D in get_parent().find_children("*", "Node3D", true, false):
		if part is PhysicsBody3D or part is Camera3D or part.name in ["Road", "Head", "Arm_L", "Arm_R", "Leg_L", "Leg_R", "Foot_L", "Foot_R"]:
			book.store_line("%d %s %s" % [Engine.get_physics_frames(), get_parent().get_path_to(part), part.global_transform])
E
  key ctrl+s; still
}
measure() { /opt/check/bin/python3 /opt/check.py "$1" && /opt/check/bin/python3 /opt/check.py typed || exit 1; }                              # with other software, which reads what was saved
connect() { # connect body_entered Count advance 1 1.0: when this happens to the selected node, call this function of the node Count. Leave out the one value that comes with the signal, and give it a number or a word instead. The node is on the second line of the list, or on LINE
  local at_x WINDOW X Y WIDTH HEIGHT SCREEN; click 1300 75; still; click 1340 109; key ctrl+a; say "$1"; still; twice 1320 $(($(reds 1204 140 5 | head -1) + 6)); wait_for "Connect a Signal"
  eval "$(xdotool getactivewindow getwindowgeometry --shell)"; at_x=$X
  [ "$WIDTH" -gt 550 ] || { click $((at_x + 110)) 682; still; }                       # "Advanced"
  click $((at_x + 100)) 374; key ctrl+a; say "$2"; still; click $((at_x + 100)) $((389 + 24 * ${LINE:-2})); still; click $((at_x + 160)) 646; key ctrl+a; say "$3"; [ "$4" = 0 ] || spin $((at_x + 546)) 622 "$4"
  if [ -n "${5:-}" ]; then # float or String, in a long menu
    click $((at_x + 530)) 308; still; case $5 in [0-9]*) click $((at_x + 498)) 242 ;; *) click $((at_x + 498)) 773 ;; esac; still
    click $((at_x + 671)) 308; still; twice $((at_x + 598)) 404; key ctrl+a; say "$5"; key Return; still
  fi
  click $((at_x + 482)) 724; wait_for "Godot Engine"; click 1210 75; still
}
settings() { click 91 39; still; key Down Return; wait_for "Project Settings"; SLOW=1; } # Project > Project Settings. This window answers more slowly than the others
setting() { click 600 212; key ctrl+a; say "$1"; still; click 273 "${2:-273}"; still; click 273 "${2:-273}"; still; } # find a setting, and open the first group that has it
settings_done() { click 799 824; SLOW=""; wait_for "Godot Engine"; }
frames() { ls ~/work/out/film 2>/dev/null | grep -c png; }                           # how many pictures of the film there are by now
until_frame() { # until_frame 96: wait for this picture of the film, for at most fifteen minutes
  local end=$((SECONDS + 900)); while [ "$(frames)" -lt "$1" ]; do [ $SECONDS -lt $end ] || { echo "No picture $1."; exit 1; }; sleep 0.05; done
}
play() { # play the open scene. Movie Maker mode saves every picture of it. A busy editor sometimes misses the key, so look whether the first picture comes
  mkdir -p ~/work/out/film; rm -f ~/work/out/film/*; key ctrl+s; still
  local try end; for try in 1 2 3; do key F6; end=$((SECONDS + 60)); while [ $SECONDS -lt $end ]; do [ "$(frames)" -eq 0 ] || return 0; sleep 0.05; done; done
  echo "The scene doesn't start."; exit 1
}
filmed() { key F8; wait_for "Godot Engine"; mkdir -p ~/work/out/"$1"; rm -f ~/work/out/"$1"/*; mv ~/work/out/film/* ~/work/out/"$1"/; } # stop, and keep the film

start() { # the project, its files, and the settings that all scenes share
  app ~/godot/Godot_v4.8-stable_linux.x86_64
  wait_for "Project Manager"; click 274 164; wait_for "Create New Project"; key ctrl+a; say "Three Cogs"; still; click 900 723; wait_for "Three Cogs"; big
  cp -r ~/work/in/{robot,textures,sounds,plants,camp,lantern} $G/ # Godot imports new files as soon as its window comes back
  local window; window=$(xdotool getactivewindow); xdotool windowminimize "$window"; sleep 1; xdotool windowactivate "$window"
  made $G/plants/fern_02_1k.gltf.import $G/textures/weathered_brown_planks_rough_1k.jpg.import $G/robot/robot.glb.import; steady 90
  drag 1314 500 1160 500; drag 145 527 145 677 # a wider Inspector, and more room for the list of nodes
  settings
  setting viewport; put 936 274 1440; put 936 305 960
  setting "anti aliasing"; choose 1134 306 3; tick 916 367
  setting "shadow filter"; choose 1134 274 5; choose 1134 360 5
  setting movie; click 946 491; still; key ctrl+a; say /home/person/work/out/film/all.png; key Return; still; put 936 551 24
  settings_done
  click 1574 39; still; click 1460 71; still                             # Movie Maker mode: each picture is drawn, saved, and only then comes the next
  click 840 39; still; click 1107 112; still; click 678 39; still        # the game gets its own window, in its full size
}
again() { # Godot crashed once in the final run, after almost four hours, while the house was being built. This opens it again. Everything saved was still there, and we went on from there
  app ~/godot/Godot_v4.8-stable_linux.x86_64; wait_for "Project Manager"; twice 700 225; wait_for "Three Cogs"; sleep 20; big; steady 60
  click 1574 39; still; click 1460 71; still                             # Movie Maker mode is the only thing that it forgets
}

joints() { # the model's 47 parts hang side by side. Give it joints, and put each part below the one that it turns with
  click 153 288; wait_for "Create New Node"; say CharacterBody3D; still; key Return; wait_for "Godot Engine"; name Robot
  bring robot.glb Model; make_local
  add Node3D Hips; place 0 0.64 0; add Node3D Torso; twin Leg_L; place 0.18 0 0; twin Leg_R; place -0.18 0 0
  pick Torso; add Node3D Head; place 0 0.78 0; twin Key; place 0 0.41 -0.29; twin Arm_L; place 0.45 0.6 0; twin Arm_R; place -0.45 0.6 0
  pick Model; add Node3D Foot_L; place 0.18 0.2 0; twin Foot_R; place -0.18 0.2 0
  local side x; for side in "L -" "R "; do
    x=${side#* }; side=${side% *}
    group arm_$side 1 1 Arm_$side ${x}0.45 -1.24 0; group hand-cuff_$side 1 1 Arm_$side ${x}0.45 -1.24 0; group hand_$side 1 1 Arm_$side ${x}0.45 -1.24 0
    group leg_$side 1 1 Leg_$side ${x}0.18 -0.64 0
    group foot_$side 1 1 Foot_$side ${x}0.18 -0.2 0; group foot-cuff_$side 1 1 Foot_$side ${x}0.18 -0.2 0 # in this order, because the search takes foot and Foot for the same
  done
  group head 1 16 Head 0 -1.42 0; group key 1 3 Key 0 -1.05 0.29; group body-hip 1 2 Hips 0 -0.64 0; group body 1 13 Torso 0 -0.64 0; group neck 1 1 Torso 0 -0.64 0
}

robot() {
  # The model. Its materials and shapes become files of their own, so that they can be changed and used again
  open robot.glb; wait_for "Advanced Import"; sleep 3
  click 207 125; still; click 249 162; wait_for "Select folder"; click 1020 874; wait_for "Extract"; click 1028 874; wait_for "Advanced Import"; steady 20
  click 207 125; still; click 263 216; wait_for "Select folder"; click 1020 874; wait_for "Set paths"; click 1028 874; wait_for "Advanced Import"; steady 20
  click 1027 874; wait_for "Godot Engine"; steady 60
  # Rust: a second surface that only shows where a cloud pattern is brightest
  open mint.tres; only detail; tick 1559 316; load 1549 436 rusty_metal_03_diff
  new 1576 343 noise; tick 1395 820; new 1564 790 "" 57; drag 1191 881 1392 881; drag 1505 881 1424 881
  only uv1; put 1220 371 1.5; tick 1397 463; save_it
  open glow.tres; only emission; put 1480 373 2.5; save_it
  joints
  pick Robot; add CollisionShape3D; only shape; new 1576 211 capsule; put 1480 272 0.4; put 1480 303 1.9; place 0 0.95 0
  save_as robot.tscn
  # What the whole world is made of
  surface planks.tres weathered_brown_planks 0.5 rough; surface grass.tres leafy_grass 0.5; only albedo; colour 1487 397 c2e0a0; save_it
  surface earth.tres grass_path_3 0.5; surface moss.tres mossy_rock 0.5; surface bark.tres bark_brown_02 1; surface brick.tres red_brick_03 0.5 rough
  new_file StandardMaterial3D flame.tres; only emission; tick 1559 316; only emission; colour 1487 342 ffb45a; put 1480 373 6; save_it
  # The night: the sky is a picture that also lights everything, and the moon is a light of its own that throws shadows
  new_file Environment night.tres; only background; choose 1487 238 3; only sky; new 1576 239 "" 57; click 1480 299; still; load 1534 359 qwantani
  only "energy mult"; put 1480 237 0.07; only ambient; choose 1487 239 3; colour 1487 269 8fb4e0; only ambient; put 1480 331 0.25; only rotation; three 1220 267 0 186 0; only tonemap; choose 1487 238 5; only glow; tick 1556 212; save_it
  new_scene Night; add WorldEnvironment; only environment; give night.tres 1487 216
  pick Night; add DirectionalLight3D Moon; turn -18 150 0; lit a9c8ff 2; only shadow; tick 1558 520; save_as night.tscn
  new_scene Lantern; bring Lantern_01; only scale; put 1220 267 1.5; make_local
  pick Lantern_01_glass; only override; small_picture; load 1549 305 flame.tres; no_shadow; pick Lantern_01 2; no_shadow
  pick Lantern; add OmniLight3D Flame; place 0 0.15 0; lit ffc48a 2.5; only range; put 1480 238 7; only shadow; tick 1558 303; save_as lantern.tscn
  portrait
}
portrait() { # a small island in the night. All of it stands on a turntable, so that a film can show the robot from every side
  new_scene Portrait; bring night.tscn; pick Portrait; add Node3D Turntable
  cylinder Ground 3.2 2.7 0.5 grass.tres; place 0 -0.25 0;
  pick Turntable; box Crate 0.6 0.5 0.6 planks.tres; place 1.05 0.25 0.8; turn 0 20 0
  pick Turntable; bring lantern.tscn; place 1.05 0.5 0.8; pick Turntable; bring robot.tscn; still
  pick Turntable; bring fern_02 Fern; place -1.6 0 -0.9; twin Fern2; place 1.9 0 -1.2; pick Turntable; bring grass_medium Grass; place -1 0 0.6
  pick Portrait; add Camera3D; place -0.9 1.25 4.2; turn 0 -14 0; only fov; put 1480 503 42; save_as portrait.tscn
  pick Portrait; add AnimationPlayer; new_move round 4; click 962 707; still; pick Turntable; only rotation # it starts by itself
  key_here 238; when 4; three 1220 267 0 360 0; key_here 238; when 0
  play; until_frame 97; filmed robot; measure robot; seen portrait Camera3D mint.tres; shot robot
}

steps() { # stand, walk and run. gait.py has the numbers, and by_hand types them: more than two hundred, at up to nine moments of each
  open robot.tscn 851; pick Robot; add AnimationPlayer
  local gait; for gait in stand walk run; do
    pick AnimationPlayer; new_move $gait 0.7; [ $gait != stand ] || { pick Hips; only transform; click 1577 388; still; } # the chain: height alone, without width
    by_hand < <(python3 -I /opt/gait.py $gait)
  done
  pick Robot
}

moves() {
  steps
  # The soft changes: a line from 0 to 2.4 metres a second, with standing, walking and running on it. In between, Godot mixes the two next to each other
  add AnimationTree; only "tree root"; new 1576 211 "" 109; only "anim player"; node_for 1470 211 AnimationPlayer
  spin 326 903 0; spin 1095 903 2.4; click 337 720; move_here 300 800 3; move_here 723 800 4; move_here 1147 800 2
  click 594 720; still; click 640 803; still; key ctrl+s; still; only ""; shot moves # all three keep in step
  # A road that repeats every four metres, and moves away below the robot. So the camera can stay where it is
  new_scene Stretch; box Meadow 4 0.3 9 grass.tres; place 0 -0.18 0
  pick Stretch; box Path 4 0.3 1.7 planks.tres; place 0 -0.15 0; pick Stretch; box Crate 0.5 0.45 0.5 planks.tres; place -1 0.2 -1.5; turn 0 25 0
  pick Stretch; bring lantern.tscn; place -1 0.425 -1.5; pick Stretch; ball Rock 0.6 moss.tres; place 0.9 -0.15 -2.6
  pick Stretch; bring fern_02 Fern; place 0.5 0 -1.6; twin Fern2; place -0.2 0 1.5; pick Stretch; bring grass_medium Grass; place 1.4 0 1.3; twin Grass2; place -1.6 0 1.7
  save_as stretch.tscn
  new_scene Moves; bring night.tscn; pick Moves; add Node3D Track; turn 0 -35 0; add Node3D Road
  bring stretch.tscn S0; place -4 0 0; local n; for n in 1 2 3 4; do twin S$n; place $((4 * n - 4)) 0 0; done
  pick Track; bring robot.tscn; turn 0 90 0; pick Moves; add OmniLight3D Glow; place 1.4 1.9 2.4; lit ffc48a 1.5; only range; put 1480 238 7
  pick Moves; add Camera3D; place 0 1.15 5.2; only fov; put 1480 503 32; save_as moves.tscn; pick Moves; watch
  editable Robot; pick Moves; add AnimationPlayer Film; new_move way 6.3; click 962 707; still; put 697 938 0.0333333; click 1139 707; still # it starts by itself. And pin it, or the panel would change when another node is selected
  local moment pace way head; by_hand 6.3 < <(python3 -I /opt/gait.py road | while read -r moment pace way; do echo "Road $moment position -$way 0 0"; done; for head in "0 -40" "0.3 -40" "0.8 0" "5.6 0" "6.1 -40"; do echo "Head ${head% *} rotation 0 ${head#* } 0"; done)
  pick AnimationTree; click 546 975; still; only blend
  while read -r moment pace way; do when "$moment"; put 1480 237 "$pace"; key_here 237; done < <(python3 -I /opt/gait.py road)
  when 0; click 1139 707; play; until_frame 152; filmed moves; measure moves
}

wall() { twin "$1"; only size; three 1220 "$(line_of)" "$2" "$3" "$4"; place "$5" "$6" "$7"; } # wall Left 0.4 2.6 12.8 -6.2 1.3 0: another block with its own size and place
seen() { # seen room Camera3D Light: a picture of the whole program, for the page. In the middle is what this camera sees, and to the right is this node or file
  local lit; open "$1.tscn" 851; steady 30; lit=$(import -window root -crop 500x1+295+962 +repage -depth 8 txt:- | tr '(,):' '    ' | awk '/^[0-9]/ && $3 > 50 { print $1; exit }')
  [ -z "$lit" ] || { click $((lit + 315)) 975; still; }                               # close what is open at the bottom, so that there is more room for the picture
  pick "$2"; steady 20; tick 312 194; case ${3:-} in "") ;; *.tres) open "$3" ;; *) pick "$3" ;; esac; only ""; at 900 975; steady 20
}
drive() { # lines of "36 Up Right": from this picture of the film on, these keys are held down. FROM is the picture to count from
  local frame keys k held=""; while read -r frame keys; do
    until_frame $((frame + ${FROM:-0})); for k in $held; do [[ " $keys " = *" $k "* ]] || xdotool keyup "$k"; done; for k in $keys; do [[ " $held " = *" $k "* ]] || xdotool keydown "$k"; done; held=$keys
  done
}
steer() {
  # The robot that you play: everything from robot.tscn, and a camera on an arm that gets shorter when a wall is in its way
  click 678 39; still; key ctrl+shift+n; called "Open Base Scene" robot.tscn; still; pick Robot; name Hero; only layer; click 1195 556; click 1217 556; click 1239 556; still # not a wall for a camera, but something that a plate on the ground can notice
  add SpringArm3D Boom; only ""; put 1480 341 4; put 1480 372 0.1; only shape; new 1576 211 sphere; put 1480 273 0.2; place 0 1.5 0; turn -12 0 0; add Camera3D; only fov; put 1480 503 62
  pick Boom; add OmniLight3D Glow; place 0.7 0.5 1.2; lit ffd2a0 0.6; only range; put 1480 238 4; pick Hero; save_as hero.tscn # a little light that always comes along
  script walker.gd <<'E'
extends CharacterBody3D

func _physics_process(delta: float) -> void:
	var stick := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	var side: Vector3 = $Boom.global_basis.x
	var way := side * stick.x + side.cross(Vector3.UP) * stick.y
	var fast := 2.4 if Input.is_key_pressed(KEY_SHIFT) else 1.2
	var pace := Vector3(velocity.x, 0, velocity.z).move_toward(way * fast, 5 * delta)
	velocity = pace + Vector3(0, velocity.y - 9.8 * delta, 0)
	move_and_slide()
	$Boom.rotation.y -= stick.x * 1.5 * delta
	if pace.length() > 0.1:
		$Model.rotation.y = lerp_angle($Model.rotation.y, atan2(pace.x, pace.z), 10 * delta)
	var real := get_real_velocity()
	$AnimationTree.set("parameters/blend_position", Vector2(real.x, real.z).length())
E
  key ctrl+s; still; click 762 39; still; click 900 700; key ctrl+Home; still; shot steer; click 678 39; still
  maze
  new_scene Steer; bring night.tscn; pick Steer; bring maze.tscn; pick Steer; bring hero.tscn; place 0 0.02 7.6; save_as steer.tscn
  pick Steer; watch
  play; drive <<'E' # into the maze, against a wall, and over the ramp
8 Up shift
36 Up Right
66 Up shift
76 Up Left
104 Up shift
122 Right shift
146 Up shift
166 Up Left
202 Up shift
286
E
  until_frame 300; filmed steer; measure steer
}
block() { add CSGBox3D "$1"; only ""; load 1536 276 "$8"; only size; three 1220 "$(line_of)" "$2" "$3" "$4"; place "$5" "$6" "$7"; } # like wall, but with a new material
disk() { add CSGCylinder3D "$1"; only ""; load 1536 371 "$7"; put 1480 215 "$2"; put 1480 246 "$3"; put 1480 277 48; place "$4" "$5" "$6"; } # disk Island 11 0.6 0 -0.35 0 grass.tres: a round one with its radius and height
maze() { # an island with walls. They are solid blocks that stop a robot, and Godot works out by itself where a robot can walk between them
  new_scene Maze; add NavigationRegion3D Floor; add CSGCombiner3D Walls; only collision; tick 1393 215
  block Ground 13.2 0.4 13.2 0 -0.2 0 earth.tres; pick Walls; disk Island 11 0.6 0 -0.35 0 grass.tres
  pick Walls; block Left 0.4 2.6 12.8 -6.2 1.3 0 brick.tres; wall Right 0.4 2.6 12.8 6.2 1.3 0
  wall FrontL 5.5 2.6 0.4 -3.65 1.3 6.2; wall FrontR 5.5 2.6 0.4 3.65 1.3 6.2; wall BackL 5.5 2.6 0.4 -3.65 1.3 -6.2; wall BackR 5.5 2.6 0.4 3.65 1.3 -6.2
  wall MiddleL 2.2 2.6 6.8 -2.3 1.3 0; wall MiddleR 2.2 2.6 6.8 2.3 1.3 0
  pick Walls; block Top 2.6 0.8 1.6 4.7 0.4 0 planks.tres; wall Up 2.6 0.3 3.105 4.7 0.255 2.261; turn 14.93 0 0; wall Down 2.6 0.3 3.105 4.7 0.255 -2.261; turn -14.93 0 0
  pick Maze; bring lantern.tscn L1; place -1.3 2.6 6.2; twin L2; place 1.3 2.6 6.2; twin L3; place 3.1 2.6 3.1; twin L4; place 5.6 0 5.6; twin L5; place 5.6 0 -5.6; twin L6; place -5.6 0 5.6; twin L7; place -5.6 0 -5.6; twin L8; place -3.1 2.6 -3.1; twin L9; place -1.8 0 8.4; twin L10; place 1.8 0 8.4; twin L11; place -5.7 0 -1.2
  pick Maze; bring fern_02 Fern; place 2.9 0 5.7; twin F2; place -3 0 5.8; twin F3; place -5.8 0 1; twin F4; place 5.7 0 -4.6; twin F5; place 2.6 0 9.6; twin F6; place -2.4 0 9.8
  save_as maze.tscn
}

chase() {
  # The robot that follows you is the same one, with a coat of rust and red eyes
  surface rust.tres rusty_metal_03 1; only metallic; put 1480 342 0.4; save_it
  new_file StandardMaterial3D red.tres; only emission; tick 1559 316; only emission; colour 1487 342 ff2a12; put 1480 373 5; save_it
  click 678 39; still; key ctrl+shift+n; called "Open Base Scene" robot.tscn; still; pick Robot; name Rusty; only layer; click 1195 556; click 1217 556; still
  coat body 1 rust; coat head 2 rust; coat head-eye-_125 1 red; coat head-eye_125 1 red; coat body-lamp-2 1 red
  pick Model; add OmniLight3D Glare; place 0 1.5 0.7; lit ff6a30 1; only range; put 1480 238 3
  # Go close to a corner before the next one is the goal, and slide along a wall in any case. Or it stands still at the first corner
  pick Rusty; add NavigationAgent3D Agent; only "path desired"; put 1480 237 0.5; only "path height"; put 1480 237 0.35; pick Rusty; only "slide angle"; put 1480 215 0; save_as rusty.tscn
  script chaser.gd <<'E'
extends CharacterBody3D

@export var prey: Node3D

func _physics_process(delta: float) -> void:
	$Agent.target_position = prey.global_position
	var way: Vector3 = $Agent.get_next_path_position() - global_position
	var near := prey.global_position.distance_to(global_position) < 1.3
	var goal := Vector3.ZERO if near else Vector3(way.x, 0, way.z).normalized() * 2.2
	var pace := Vector3(velocity.x, 0, velocity.z).move_toward(goal, 5 * delta)
	velocity = pace + Vector3(0, velocity.y - 9.8 * delta, 0)
	move_and_slide()
	if pace.length() > 0.1:
		$Model.rotation.y = lerp_angle($Model.rotation.y, atan2(pace.x, pace.z), 10 * delta)
	var real := get_real_velocity()
	$AnimationTree.set("parameters/blend_position", Vector2(real.x, real.z).length())
E
  key ctrl+s; still
  gate
  # The first robot runs through the middle, and the gate closes behind it. Seen from above, and once more from behind the gate
  new_scene Chase; bring night.tscn; pick Chase; bring maze.tscn; pick Chase; bring hero.tscn; place 0 0.02 6.8; pick Chase; bring rusty.tscn; place 0.2 0.02 10; only prey; node_for 1470 211 Hero
  pick Chase; add Camera3D Above; place 0 17.5 6.5; turn -70 0 0; only fov; put 1480 503 45; only current; tick 1390 507; save_as chase.tscn; pick Chase; watch
  run_away 340; filmed chase; measure chase
  pick Chase; add Camera3D Eye; place 0.5 1.3 -3.4; turn 0 172 0; only fov; put 1480 503 40; pick Above; only current; click 1390 507; still; pick Eye; only current; tick 1390 507
  run_away 150; filmed chase-eye; seen chase Above Rusty; shot chase
}
run_away() { play; printf '%s\n' "8 Up shift" "126" | drive; until_frame "$1"; }
coat() { pick "$1" "$2"; only override; small_picture; load 1549 305 "$3.tres"; }     # another material for this part, only in this scene
gate() { # A gate of iron bars waits below the ground. When you step on a plate behind it, it comes up, and Godot works out the ways again
  open maze.tscn 851; pick Floor; add AnimatableBody3D Gate; add CollisionShape3D; only shape; click 1470 211; still; three 1210 301 2.4 2.6 0.2
  pick Gate; cylinder B1 0.05 0.05 2.6 steel.tres; place -1.05 0 0; local n; for n in 2 3 4 5 6 7; do twin B$n; place "$(python3 -c "print(round(-1.4 + 0.35 * $n, 2))")" 0 0; done
  pick Gate; box Beam 2.4 0.12 0.1 steel.tres; place 0 0.9 0; twin Beam2; place 0 -0.7 0
  pick Gate; place 0 -1.6 0; pick Floor; only navigation; new 1576 211 "" 62; still; find_ways # while the gate is down
  pick Maze; add Area3D Plate; only mask; click 1192 307; click 1239 307; still; add CollisionShape3D; pick Plate; place 0 1 -1.6
  pick Maze; add AnimationPlayer Close; new_move close 1.5 once; pick Gate; place 0 -1.6 0; key_position; when 0.6; place 0 1.3 0; key_position
  call_at 0.7 Floor bake_navigation_mesh; when 0
  pick Plate; connect body_entered Close play 1 close; key ctrl+s; still
}
find_ways() { # "Bake NavigationMesh". Then look whether the map goes through the middle of the maze
  local try; for try in 1 2 3; do click 414 145; sleep 3; still; key ctrl+s; still; ! /opt/check/bin/python3 /opt/check.py ways || return 0; done; exit 1
}
key_position() { key_here $(($(line_of) - 29)); }                                    # from here on it stands there
call_at() { # call_at 0.7 Floor bake_navigation_mesh: at this moment of the animation, call that function of this node. It becomes the last track, the second one or ROW
  click 304 745; still; click 394 896; wait_for "Pick a node"; from_list "$2"; call_here "$1" "$3"
}
call_here() { # once more on the same track: call_here 0.35 play
  local x top w; x=$(python3 -c "print(round(479 + 100 * $1))"); wheel 500 830 down 60; still; click "$x" "${ROW:-859}" 3; still # the menu for it is longer when a key is selected, and then it opens higher up
  top=$(for w in $(xdotool search --onlyvisible --name ""); do xdotool getwindowgeometry --shell "$w" | tr '\n' ' '; echo; done | sed -n "s/.* X=$x Y=\([0-9]*\) .*/\1/p" | tail -1)
  click $((x + 40)) $((${top:-859} + 18)); wait_for "Select Method"; say "$2"; still; key Return; wait_for "Godot Engine"
}

tint() { # like colour, for a window that doesn't start in the field with the colour's code. Its place depends on the room that there is
  local w top; click "$1" "$2"; still; w=$(xdotool getactivewindow); top=$(for w in $(xdotool search --onlyvisible --name ""); do xdotool getwindowgeometry --shell "$w" | tr '\n' ' '; echo; done | sed -n 's/.* X=\([0-9]*\) Y=\([0-9]*\) WIDTH=316 .*/\1 \2/p' | tail -1)
  [ -n "$top" ] || { echo "No window for the colour."; exit 1; }
  click $((${top% *} + 183)) $((${top#* } + 523)); key ctrl+a; say "$3"; key Return; still; key Escape; still
}
fade() { # fade 0 ffc060ff 1 ff300000: the colours of a particle from its start to its end. The last two signs say how solid it is
  only color; new 1576 399 "" 57; still; click 1500 461; still; while [ $# -gt 1 ]; do click "$(python3 -c "print(round(1203 + 302 * $1))")" 553; still; tint 1541 540 "$2"; shift 2; done
}
swell() { # swell 0 0.4 0.3 1 1 0.1: how big it is from its start to its end
  only scale; new 1575 537 CurveTexture; still; click 1500 676; still; while [ $# -gt 1 ]; do click "$(python3 -c "print(round(1222 + 328 * $1))")" "$(python3 -c "print(round(899 - 127 * $2))")"; still; shift 2; done
}
dust() { # dust puff.tres 2 4: a material for small flat pictures, with their own colours. How are they mixed with what is behind them, and how do they turn to the camera?
  new_file StandardMaterial3D "$1"; only transparency; [ "$2" = 1 ] || choose 1487 374 "$2"; choose 1487 343 2; only "shading mode"; choose 1487 343 1
  only "as albedo"; tick 1391 343; only albedo; load 1549 428 soft.tres; [ "$3" = 1 ] || { only billboard; choose 1487 342 "$3"; only "keep scale"; tick 1391 343; }; save_it
}
bridge() {
  # A robot that you play weighs nothing for Godot. So below its feet comes a zone in which everything is pulled down harder
  open hero.tscn 851; pick Hero; add Area3D Weight; only gravity; choose 1487 238 2; put 1480 360 90; add CollisionShape3D; only shape; click 1470 211; still; three 1210 301 0.5 0.4 0.4; pick Weight; place 0 -0.1 0; pick Hero; only "max angle"; put 1480 237 60; key ctrl+s; still
  # One plank with a hinge at its end, then thirteen copies. Each hangs from the one before it, and the first and the last hang from the world
  new_scene Bridge; add RigidBody3D Plank_A; only mass; put 1480 214 4; only damp; put 1480 269 0.2; put 1480 353 1.5; add CollisionShape3D; only shape; click 1470 211; still; three 1210 301 1.6 0.08 0.42
  pick Plank_A; box Board 1.6 0.08 0.4 planks.tres; pick Plank_A; cylinder Rope1 0.03 0.03 0.46 bark.tres; turn 90 0 0; place -0.83 0 0; twin Rope2; place 0.83 0 0
  pick Plank_A; add HingeJoint3D Hinge; turn 0 90 0; place 0 0 -0.225; only node; node_for 1461 250 Plank_A
  local name y z angle last="" n=0; while read -r name y z angle; do [ $name = A ] && pick Plank_A || twin Plank_$name; place 0 "$y" "$z"; turn "$angle" 0 0; done < <(python3 -I /opt/chain.py 14 0.45 6.14)
  add HingeJoint3D Last; turn 0 90 0; place 0 0 0.225; only node; node_for 1461 250 Plank_N
  for name in A B C D E F G H I J K L M N; do n=$((n + 1)); [ -z "$last" ] || { pick Hinge $n; only node; node_for 1461 281 Plank_$last; }; last=$name; done
  # Two islands, with posts that hold the ropes
  pick Bridge; add CSGCombiner3D Ground; only collision; tick 1393 215; disk Island1 4 0.8 0 -0.44 -7 grass.tres; pick Ground; disk Island2 4 0.8 0 -0.44 7 grass.tres
  pick Ground; block Path1 1.6 0.1 4 0 -0.08 -5.1 planks.tres; wall Path2 1.6 0.1 4 0 -0.08 5.1
  pick Ground; block PostA 0.16 1.3 0.16 -0.95 0.35 -3.2 bark.tres; wall PostB 0.16 1.3 0.16 0.95 0.35 -3.2; wall PostC 0.16 1.3 0.16 -0.95 0.35 3.2; wall PostD 0.16 1.3 0.16 0.95 0.35 3.2
  pick Bridge; bring lantern.tscn L1; place -0.95 1 -3.2; twin L2; place 0.95 1 3.2; twin L3; place -0.95 1 3.2; twin L4; place 0.95 1 -3.2; pick Bridge; ball Rock 0.8 moss.tres; place -2.2 -0.1 -5.4; twin Rock2; place 2.4 -0.2 5.8
  pick Bridge; bring fern_02 Fern; place 1.6 -0.04 -4.6; twin F2; place -1.7 -0.04 4.8; pick Bridge; bring grass_medium Grass; place -1.5 -0.04 -4.3; twin Grass2; place 1.6 -0.04 4.4; save_as bridge.tscn
  # More exact physics, or the hinges open by three centimetres when somebody walks on them
  settings; setting "velocity steps"; spin 936 274 40; setting "position steps"; spin 936 274 10; setting "ticks per second"; spin 936 250 120; settings_done
  # The robot walks over it, seen from the side
  new_scene Swing; bring night.tscn; pick Swing; bring bridge.tscn; pick Swing; bring hero.tscn; place 0 0.02 4.6
  pick Swing; add Camera3D Side; place 7 0.95 0; turn -3 90 0; only fov; put 1480 503 42; only current; tick 1390 507; pick Swing; save_as swing.tscn; watch
  play; printf '%s\n' "24 Up" "250" | drive; until_frame 400; filmed bridge; measure bridge; seen swing Side; click 321 975; steady 20; shot bridge # with the messages below it, the picture is as wide as the film's
}
flow() { # flow sparks.tres "0 1 0" 25 1.5 3 "0 0.5 0" 0.02 0.04: a new way to fly. Where to, how many degrees to each side, how fast at the least and at the most, what pulls at it, and how big
  new_file ParticleProcessMaterial "$1"; only direction; three 1221 289 $2; only spread; put 1480 261 "$3"; only initial; put 1433 368 "$5"; put 1235 368 "$4"
  only gravity; three 1221 289 $6; only scale; put 1433 504 "$8"; put 1246 504 "$7"
}
from_ball() { only shape; choose 1489 381 2; only "sphere radius"; put 1480 261 "$1"; } # they start anywhere in a ball of this size
from_box() { only shape; choose 1489 381 4; only "box extents"; three 1221 289 "$@"; }
swirl() { only turbulence; tick 1558 210; only "noise strength"; put 1480 237 "$1"; }   # the air pushes them around
particles() { # particles Flames flames.tres puff.tres 48 0.9: a new node that throws out these particles, so many at a time. Each lives so many seconds
  add GPUParticles3D "$1"; only amount; spin 1480 215 "$4"; only lifetime; put 1480 237 "$5"; only preprocess; put 1480 237 "$5"
  only "process material"; give "$2" 1487 238; only override; load 1546 273 "$3"
}
tall() { only "pass 1"; click 1450 255; still; put 1480 487 "$1"; put 1480 520 "$2"; }  # each particle is a small flat picture. How wide and how high is it?
fire() { # flames, smoke and sparks are three lots of small soft dots. The only picture in them is the white spot
  dust puff.tres 2 4; dust haze.tres 1 4
  flow flames.tres "0 1 0" 8 1.2 2.2 "0 0.9 0" 0.25 0.6; from_ball 0.17; swirl 0.2; fade 0 ffb040d0 0.35 ff8420c0 1 d02a0000; only color; colour 1490 368 ffa858a8; swell 0 0.5 0.25 1 1 0.3; save_it
  flow smoke.tres "0 1 0" 12 0.5 0.9 "0.15 0.1 0" 0.7 1.3; from_ball 0.15; swirl 0.8; fade 0 48505c00 0.25 48505c50 1 39404c00; swell 0 0.3 1 1; save_it
  flow sparks.tres "0 1 0" 22 1.4 2.8 "0 0.4 0" 0.02 0.045; from_ball 0.2; swirl 2; fade 0 ffd080ff 0.6 ff8020ff 1 ff300000; save_it
  new_scene Fire; bring stone_fire_pit Pit; pick Fire; particles Flames flames.tres puff.tres 64 0.7; place 0 0.15 0; tall 0.4 1.3
  pick Fire; cylinder Log1 0.055 0.06 0.62 bark.tres; turn 62 0 0; place 0 0.16 0.12; twin Log2; turn 62 125 0; place 0.12 0.16 -0.06; twin Log3; turn 62 235 0; place -0.12 0.16 -0.06
  pick Fire; particles Smoke smoke.tres haze.tres 20 3.5; place 0 0.9 0; pick Fire; particles Sparks sparks.tres puff.tres 26 1.6; place 0 0.2 0
  # The light flickers and moves a little, so that the shadows dance
  pick Fire; add OmniLight3D Blaze; place 0 0.7 0; lit ff7a30 4.5; only range; put 1480 238 9; only shadow; tick 1558 303
  pick Fire; add AnimationPlayer; new_move flicker 1.6; click 962 707; still; pick Blaze; only light; local at strong; while read -r at strong; do when "$at"; put 1480 303 "$strong"; key_here 303; done <<'E'
0 4.5
0.2 3.3
0.35 5.4
0.6 3.9
0.75 5.8
0.95 3.6
1.2 5.1
1.4 4
1.6 4.5
E
  only position; local x y z; while read -r at x y z; do when "$at"; three 1220 "$(line_of)" "$x" "$y" "$z"; key_position; done <<'E'
0 0 0.7 0
0.4 0.05 0.75 0.03
0.8 -0.04 0.68 -0.04
1.2 0.03 0.73 -0.03
1.6 0 0.7 0
E
  when 0; save_as fire.tscn
}
camp() { # an island with a roof on four posts, and the fire in front of it. The rain is one more lot of particles: long, thin and quick
  new_scene Camp; add CSGCombiner3D Ground; only collision; tick 1393 215
  disk Island 5.2 0.6 0 -0.3 0 grass.tres; pick Ground; disk Earth 2.5 0.1 0.3 -0.045 0.5 earth.tres
  pick Ground; block Post1 0.14 2.53 0.14 -2.4 1.265 0.3 bark.tres; wall Post2 0.14 2.53 0.14 0.6 1.265 0.3; wall Post3 0.14 2.81 0.14 -2.4 1.405 -1.7; wall Post4 0.14 2.81 0.14 0.6 1.405 -1.7
  pick Ground; block Roof 3.5 0.1 2.7 -0.9 2.72 -0.7 planks.tres; turn 8 0 0; pick Ground; block Crate 0.55 0.5 0.55 -1.9 0.25 -1.1 planks.tres; turn 0 15 0
  pick Ground; disk Log 0.2 1.5 2.4 0.2 -0.4 bark.tres; turn 0 50 90
  pick Camp; bring fire.tscn; place 1.2 0 0.8; pick Camp; bring lantern.tscn; place -1.9 0.5 -1.1; pick Camp; bring fern_02 Fern; place -3.2 0 0.6; twin F2; place 2.6 0 -2; twin F3; place -1 0 -2.9; pick Camp; bring grass_medium Grass; place 3 0 1.4; twin Grass2; place -2.9 0 1.9
  dust drop.tres 1 1
  flow splash.tres "0 1 0" 60 0.7 1.5 "0 -9.8 0" 0.03 0.06; only color; colour 1490 368 c8daf0c0; only collision; choose 1489 237 2; save_it
  flow rain.tres "0 -1 0" 1.5 8 9.5 "0 -9.8 0" 1 1; from_box 4.8 0.1 4.8; only color; colour 1490 368 a9c3e670; only collision; choose 1489 237 3; only "sub emitter"; choose 1489 237 5; spin 1480 269 3; save_it
  pick Camp; particles Splash splash.tres haze.tres 3000 0.35
  pick Camp; particles Rain rain.tres drop.tres 1400 1; place 0 6.5 0; only fixed; spin 1480 268 120; only align; choose 1487 238 4; tall 0.014 0.35; only "sub emitter"; node_for 1480 215 Splash
  # Where does it stay dry? This looks down from above, again and again, and remembers how high everything is
  pick Camp; add GPUParticlesCollisionHeightField3D Cover; only ""; three 1220 244 10 7 10; choose 1487 306 2; place 0 3 0; save_as camp.tscn
}
weather() {
  fire; camp
  new_scene Weather; bring night.tscn; pick Weather; bring camp.tscn; pick Weather; bring robot.tscn; place -0.7 0 -0.3; turn 0 45 0
  pick Weather; add Camera3D; place 0.2 1.75 5.4; turn -5 0 0; only fov; put 1480 503 42; save_as weather.tscn
  # It warms its hands, and looks up at the rain
  editable Robot; pick AnimationTree; only active; click 1385 250; still; pick Weather; add AnimationPlayer Film; new_move warm 6; click 962 707; still; put 697 938 0.0333333; click 1139 707; still
  by_hand 6 <<'E'
Arm_L 0 rotation -50 0 6
Arm_L 1 rotation -57 0 4
Arm_L 2 rotation -48 0 6
Arm_L 3 rotation -40 0 7
Arm_L 4 rotation -48 0 6
Arm_L 5 rotation -56 0 4
Arm_L 6 rotation -50 0 6
Arm_R 0 rotation -56 0 -4
Arm_R 1 rotation -48 0 -6
Arm_R 2 rotation -52 0 -5
Arm_R 3 rotation -42 0 -7
Arm_R 4 rotation -52 0 -5
Arm_R 5 rotation -48 0 -6
Arm_R 6 rotation -56 0 -4
Head 0 rotation 8 12 0
Head 1.6 rotation 8 12 0
Head 2.4 rotation -22 -14 6
Head 3.8 rotation -22 -8 -4
Head 4.6 rotation 8 12 0
Head 6 rotation 8 12 0
E
  when 0; click 1139 707; play; until_frame 170; filmed weather; measure weather; seen weather Camera3D; shot weather
}
slab() { # slab Floor 4.4 0.2 5.4 0 -0.1 0 planks.tres: a block that light can be stored on. For that, each side of it needs its own place in a picture ("UV2")
  add MeshInstance3D "$1"; only mesh; small_picture; click 1470 230; still; three 1210 492 "$2" "$3" "$4"; tick 1391 799; load 1538 645 "$8"; place "$5" "$6" "$7"
}
light() {
  # While the "Script" tab is open, Godot doesn't draw the room again after each change of the mirror.
  # The robot moves, so no light is stored on it. It takes its light from points in the room
  open robot.tscn 851; find_node t:MeshInstance3D; wheel 130 400 up 60; still; click 130 "$(row 1)"; wheel 130 400 down 60; still; xdotool keydown shift; click 130 652; xdotool keyup shift; still
  only "global illumination"; choose 1487 273 3; find_node ""; key ctrl+s; still
  new_file StandardMaterial3D plaster.tres; only albedo; colour 1487 397 ece4d4; only roughness; put 1480 342 0.95; save_it
  new_file StandardMaterial3D redwall.tres; only albedo; colour 1487 397 c0281a; only roughness; put 1480 342 0.9; save_it
  new_file Environment morning.tres; only background; choose 1487 238 2; colour 1487 269 b8d4ff; only ambient; choose 1487 239 2; only reflected; choose 1487 239 2; only tonemap; choose 1487 238 5; only glow; tick 1556 212; save_it
  # A closed room. All its light comes through one window. Each side ends where the next one begins, because light is also worked out for what lies hidden inside a wall, and that dark would shine through as a seam
  new_scene Room; add WorldEnvironment; only environment; give morning.tres 1487 216; pick Room; slab Floor 4 0.2 5 0 -0.1 0 planks.tres; pick Room; slab Ceiling 4 0.2 5 0 2.9 0 plaster.tres
  pick Room; slab Red 0.2 2.8 5 -2.1 1.4 0 redwall.tres; pick Room; slab Back 4 2.8 0.2 0 1.4 -2.6 plaster.tres; pick Room; slab Front 4.4 2.8 0.2 0 1.4 2.6 plaster.tres
  pick Room; slab Below 0.2 1.1 5 2.1 0.55 0 plaster.tres; pick Room; slab Over 0.2 0.4 5 2.1 2.6 0 plaster.tres; pick Room; slab Beside1 0.2 1.3 1.4 2.1 1.75 -1.8 plaster.tres; pick Room; slab Beside2 0.2 1.3 2.1 2.1 1.75 1.45 plaster.tres
  pick Room; slab Bar1 0.06 1.3 0.05 2.1 1.75 -0.35 planks.tres; pick Room; slab Bar2 0.06 0.05 1.5 2.1 1.75 -0.35 planks.tres; pick Room; slab Sill 0.3 0.06 1.7 2.05 1.1 -0.35 planks.tres; pick Room; slab Eave 0.2 0.5 5.4 2.3 2.85 0 planks.tres
  pick Room; slab Shell1 4.8 0.1 5.8 0 3.06 0 planks.tres; pick Room; slab Shell2 4.8 3.3 0.1 0 1.5 -2.76 planks.tres; pick Room; slab Shell3 0.1 3.3 5.8 -2.26 1.5 0 planks.tres # or the sky shines in through the corners
  pick Room; slab Crate 0.6 0.55 0.6 -1.55 0.275 0.05 planks.tres; turn 0 12 0; pick Room; ball Ball 0.26 plaster.tres; only mesh; tick 1388 833; place -1.55 0.81 0.05; turn 0 -118 0 # its seam looks at the wall
  pick Room; bring robot.tscn; place 0.25 0 -1; turn 0 30 0
  pick Room; add DirectionalLight3D Sun; turn -16 70 0; lit ffd9a0 9; only shadow; tick 1558 520
  click 762 39; still; pick Room; add ReflectionProbe Mirror; only ""; three 1216 365 6.6 5 7.6; tick 1385 486; only ambient; choose 1487 238 1; place 0 1.4 0
  pick Room; add Camera3D; place 0.9 1.45 2.3; turn -6 16 0; only fov; put 1480 503 62; save_as room.tscn
  play; until_frame 40; filmed light-before
  # Work the light out. Godot does it without a graphics card, too
  click 678 39; steady 20; pick Room; add LightmapGI Light; only quality; choose 1487 237 3; only "texel scale"; put 1480 237 4; only bounce; spin 1480 237 5; only environment; choose 1487 237 4; colour 1487 269 b8d4ff; put 1480 300 6
  click 352 145; wait_for "Select lightmap bake file"; key Return; made ~/three-cogs/room.lmbake; wait_for "Godot Engine"; still 5; key ctrl+s; still 3
  play; until_frame 40; filmed light; measure light; seen room Camera3D Light; shot light
}
soft() { # a white spot with a soft edge. Godot makes it itself, out of a gradient
  new_file GradientTexture2D soft.tres; only gradient; click 1500 502; still; choose 1480 681 3; click 1175 596; still; tint 1546 581 ffffffff; click 1509 596; still; tint 1546 581 ffffff00
  only fill; choose 1480 525 2; put 1480 555 0.5; put 1480 588 0.5; put 1480 652 0.5; save_it
}
dome() { add CSGSphere3D "$1"; only ""; load 1536 340 grass.tres; put 1480 215 "$2"; put 1480 246 64; put 1480 277 32; place "$3" "$4" "$5"; } # dome Hill1 6 -4.5 -4.8 -1: a ball, sunk so deep that only its top looks out
land() {
  # Is there a tool for it? Godot looks for three words among everything that it can make
  local word; new_scene Land; click 41 75; key ctrl+a; wait_for "Create New Node"; for word in landscape heightmap terrain; do key ctrl+a; say $word; still 2; done; shot land-search; key Escape; still
  # There is none. So the hills are balls that are sunk into the ground, and the path is a row of brown spots
  soft; pick Land; add CSGCombiner3D Ground; only collision; tick 1393 215; only layers; click 1210 319; still; disk Island 11 0.8 0 -0.4 0 grass.tres
  pick Ground; dome Hill1 6 -4.5 -4.8 -1; pick Ground; dome Hill2 7 4.8 -6 1.5; pick Ground; dome Hill3 9 1.2 -7.4 -5.5
  pick Land # paint on the ground alone (its second layer), and not on the robot
  add Decal Path1; only albedo; load 1549 238 soft.tres; only modulate; colour 1487 238 b08a5cff; only "cull mask"; click 1196 273; still; only size; three 1220 244 2.4 6 2.4; place 0.5 0.5 8.8
  local x z n=1; while read -r x z; do n=$((n + 1)); twin Path$n; place "$x" 0.5 "$z"; done <<'E'
0.7 7.8
0.9 6.8
0.9 5.8
0.7 4.8
0.4 3.8
0.1 2.8
0 1.8
0 0.8
0.2 -0.2
0.5 -1.2
0.7 -2.2
0.7 -3.2
0.6 -4.2
0.5 -5.2
E
  pick Land; bring lantern.tscn L1; place 1.4 0 6.4; twin L2; place -1.9 0 2.6; twin L3; place -3.4 0.2 -4.6
  pick Land; ball Rock 0.7 moss.tres; place 2.4 0 4.2; twin Rock2; place -6.8 0.1 3.4
  pick Land; bring fern_02 Fern; place -2.8 0 4.6; twin F2; place 3.4 0 5.6; twin F3; place -4.4 1.18 -0.6; twin F4; place 4.6 0.98 1; twin F5; place 2.9 0.9 -3; twin F6; place -5.4 0 4.4
  pick Land; bring grass_medium Grass; place -1.8 0 5.6; twin G2; place 1.7 0 2.4; twin G3; place -3.6 1 0.6; twin G4; place 1 1.3 -3.6; twin G5; place 3.6 0.8 2.6; save_as land.tscn
  # The robot runs up the highest hill
  new_scene Hills; bring night.tscn; turn 0 70 0; pick Hills; bring land.tscn; pick Hills; bring hero.tscn; place 0.6 0.02 6
  pick Hills; add Camera3D Eye; place -3.6 2.6 10.4; turn -12 -19 0; only fov; put 1480 503 42; only current; tick 1390 507; pick Hills; save_as hills.tscn; watch
  play; printf '%s\n' "10 Up shift" "125" | drive; until_frame 170; filmed land; measure land
}
brass() { new_file StandardMaterial3D brass.tres; only albedo; colour 1487 397 e8b04a; only metallic; put 1480 342 0.7; only roughness; put 1480 342 0.35; only emission; tick 1559 316; only emission; colour 1487 342 ff9a20; put 1480 373 0.35; save_it; }
cog() { # a cog that turns in the air. It is a zone that notices one robot only, the one that you play
  brass
  key ctrl+n; still; click 153 288; wait_for "Create New Node"; say Area3D; still; key Return; wait_for "Godot Engine"; name Cog
  only mask; click 1192 307; click 1239 307; still; add CollisionShape3D; only shape; new 1576 211 sphere; put 1480 273 0.5; place 0 0.7 0
  pick Cog; add Node3D Turn; place 0 0.7 0; add CSGCombiner3D Wheel; turn 90 0 0; disk Plate 0.21 0.09 0 0 0 brass.tres
  local n; for n in 0 1 2 3; do pick Wheel; block Teeth$n 0.6 0.085 0.12 0 0 0 brass.tres; turn 0 $((45 * n)) 0; done
  pick Wheel; disk Hole 0.09 0.2 0 0 0 brass.tres; only operation; choose 1487 286 3
  pick Cog; add OmniLight3D Shine; place 0 0.7 0.5; lit ffb050 0.6; only range; put 1480 238 2; pick Cog; add AnimationPlayer; new_move turn 4; click 962 707; still; pick Turn; only rotation
  key_here 238; when 4; three 1220 267 0 360 0; key_here 238; when 0; save_as cog.tscn
  pick Cog; LINE=1 connect body_entered Cog queue_free 1; key ctrl+s; still # who touches it, takes it
}
house() { # the robot's home. Its door is shut
  new_file StandardMaterial3D pane.tres; only emission; tick 1559 316; only emission; colour 1487 342 ffb45a; put 1480 373 1.6; save_it
  new_scene House; add CSGCombiner3D Walls; only collision; tick 1393 215; block Floor 3.4 0.2 2.8 0 -0.07 0 planks.tres
  pick Walls; block FrontL 1 2.5 0.2 -1.1 1.25 1.2 brick.tres; wall FrontR 1 2.5 0.2 1.1 1.25 1.2; wall Over 1.2 0.4 0.2 0 2.3 1.2; wall Left 0.2 2.5 2.2 -1.5 1.25 0; wall Right 0.2 2.5 2.2 1.5 1.25 0; wall Back 3.2 2.5 0.2 0 1.25 -1.2; wall Chimney 0.45 1.6 0.45 -0.95 3.5 -0.4
  pick Walls; block Roof1 2.42 0.12 3.2 -0.97 3.1 0 bark.tres; turn 0 0 38; twin Roof2; place 0.97 3.1 0; turn 0 0 -38
  pick House; add MeshInstance3D Gable; shape prism; three 1213 523 3.2 1.25 0.18; load 1538 678 brick.tres; place 0 3.125 1.2; twin Gable2; place 0 3.125 -1.2
  pick House; box Pane 0.5 0.6 0.22 pane.tres; place -1.1 1.45 1.2; twin Pane2; place 1.1 1.45 1.2
  pick House; box Bar 0.05 0.6 0.26 planks.tres; place -1.1 1.45 1.2; twin Bar2; place 1.1 1.45 1.2; pick House; box Beam 0.6 0.05 0.26 planks.tres; place -1.1 1.45 1.2; twin Beam2; place 1.1 1.45 1.2
  pick House; box Table 0.5 0.6 0.5 planks.tres; place 0.9 0.3 -0.7; pick House; bring lantern.tscn; place 0.9 0.6 -0.7
  pick House; add OmniLight3D Warm; place 0 1.9 -0.2; lit ffb060 5; only range; put 1480 238 8; only shadow; tick 1558 303
  # The door turns around its left side
  pick House; add AnimatableBody3D Door; box Wood 1.2 2.07 0.08 planks.tres; place 0.6 1.04 0; pick Door; ball Knob 0.05 brass.tres; place 1.08 1 0.08
  pick Door; add CollisionShape3D; only shape; click 1470 211; still; three 1210 301 1.2 2.07 0.08; place 0.6 1.04 0; pick Door; place -0.6 0.03 1.2
  pick House; add AnimationPlayer Open; new_move open 1.2 once; pick Door; only rotation; key_position; when 1.2; turn 0 100 0; key_position; when 0
  score; save_as house.tscn; pick Score; still 2; shot rules
}
score() { # the rules of the game, without code. A number on the screen, and four short animations that change it. The last one opens the door
  pick House; add CanvasLayer Screen; add Label Number; only "font size"; tick 1211 382; put 1440 382 64; only position; put 1427 295 48; put 1427 327 32
  pick House; add AnimationPlayer Count; only process; choose 1487 273 3 # it only goes on when it is pushed
  local text name; while read -r text name; do
    pick Count; new_move "$name" 1 once; pick Number; only text; click 1300 290; key ctrl+a; say "$text of 3 cogs"; still; at 1560 215; at 1564 215; xdotool keydown shift; xdotool click 1; xdotool keyup shift; still
  done <<'E'
0 no cogs
1 one cog
2 two cogs
3 door opens
E
  pick Count; call_at 0 Open play; click 479 859; still; only ""; click 1200 307; still; click 1195 331; still; click 1500 387; key ctrl+a; say open; key Return; still
  # Four boxes, one for each animation, and an arrow from each to the next
  pick House; add AnimationTree Score; only "tree root"; new 1576 211 "" 155; only "anim player"; node_for 1470 211 Count; only process; choose 1487 273 3
  move_here 620 760 3 3; move_here 770 760 4 3; move_here 920 760 5 3; move_here 1070 760 2 3
  click 369 671; still; choose 565 671 3; drag 510 797 620 760; drag 620 760 770 760; drag 770 760 920 760; drag 920 760 1070 760; still; click 312 671; still
  pick House; connect ready Score advance 0 1.0 # at the start, into the first box
}
rules() {
  cog; house
  # The robot's garden. Three cogs lie on the way to the house
  new_scene Rules; bring night.tscn; pick Rules; add CSGCombiner3D Ground; only collision; tick 1393 215; disk Island 8 0.8 0 -0.4 0 grass.tres; pick Ground; block Porch 1.6 0.1 1.2 0 -0.02 -1.7 planks.tres
  pick Rules; bring house.tscn; place 0 0 -3.6; pick Rules; bring cog.tscn Cog1; place -2.95 0 2.4; twin Cog2; place -0.4 0 1.6; twin Cog3; place 0.8 0 0.1
  pick Rules; bring lantern.tscn L1; place -1.3 0 -1.6; twin L2; place 2.6 0 1.6; twin L3; place -4 0 3
  pick Rules; bring fern_02 Fern; place 1.9 0 -1.9; twin F2; place -2.4 0 -2; twin F3; place 3 0 0.6; pick Rules; bring grass_medium Grass; place -1.6 0 0.2; twin G2; place 1.8 0 2.6; twin G3; place -4 0 0.6
  pick Rules; bring hero.tscn; place -3 0.02 4.6; pick Rules; add Camera3D Eye; place 3.5 3 9.5; turn -10 30 0; only fov; put 1480 503 42; only current; tick 1390 507; save_as rules.tscn
  # When a cog is touched, and once more when it is gone, it pushes the boxes on by one second
  editable House; local n; for n in 1 2 3; do pick Cog$n; LINE=3 connect body_entered Score advance 1 1.0; LINE=3 connect tree_exiting Score advance 0 1.0; done; pick Rules; watch
  play; drive <<'E'
8 Up shift
30 Up Right shift
52 Up shift
74 Up Left shift
96
124 Up
170
E
  until_frame 190; filmed rules; measure rules
}
sound() { # sound Fire fire.wav -4 3D: something that makes this sound, so loud. With 3D it is louder when you are near it
  add "AudioStreamPlayer${4:-}" "$1"; only stream # while an animation is open, there is a key next to each setting, which moves the folder to the left
  load "$(import -window root -crop 1x1+1588+209 -format '%[fx:mean>0.135?1518:1550]' info:)" 217 "$2"; only volume; put 1440 215 "$3"
}
plays() { only autoplay; tick 1392 215; }                                            # by itself, from the start
noises() { # steps, cogs and the door
  local n
  open robot.tscn 851; pick Robot; sound Step step.wav -14 3D; for n in 2 4; do # running and walking
    pick AnimationPlayer; click 795 707; still; click 720 $((720 + 23 * n)); still; ROW=866; call_at 0 Step play; call_here 0.35 play; done; key ctrl+s; still; ROW=""
  open house.tscn 851; pick House; sound Ding cog.wav -4; pick House; sound Creak door.wav -4
  pick Open; call_at 0 Creak play; pick Count; for n in 2 4 5; do click 795 707; still; click 720 $((720 + 23 * n)); still; call_at 0 Ding play; done; key ctrl+s; still
}
next_scene() { # next_scene Menu: a node that goes on to another scene when it is told to. The scene has to be saved already
  pick "$1"; add Node Next; script next.gd <<'X'
extends Node

@export_file("*.tscn") var scene: String

func go() -> void:
	get_tree().change_scene_to_file.call_deferred(scene)
X
  key ctrl+s; still
}
leads_to() { # leads_to menu.tscn game.tscn: and which scene is it? Godot only takes a file that is there already
  open "$1" 851; pick Next; only scene; click 1468 216; key ctrl+a; say "res://$2"; key Return; still; key ctrl+s; still
  grep -q '^scene = ' "$G/$1" || { echo "$1 leads nowhere."; exit 1; }
}
label() { # label Title "Three Cogs" 120 80 90: words on the screen, with their size and place
  add Label "$1"; only text; click 1300 290; key ctrl+a; say "$2"; still; only "font size"; tick 1211 382; put 1440 382 "$3"; only position; put 1427 295 "$4"; put 1427 327 "$5"
}
button() { # button Play 56 84 260: a button that has the keyboard from the start, so that Return is enough
  add Button "$1"; only text; click 1300 290; key ctrl+a; say "$1"; still; only "font size"; tick 1213 331; put 1459 331 "$2"; only position; put 1443 331 "$3"; put 1443 364 "$4"
}

world() { # everything from the other jobs, one island after the other
  local TAB=762; new_scene Game; click 762 39; still # the "Script" tab. While it is open, Godot doesn't draw the whole world again after each step
  bring night.tscn; pick Game; bring land.tscn; pick Game; bring bridge.tscn; place 0 0 -20; pick Game; bring camp.tscn; place 0 0 -35; pick Game; bring maze.tscn; place 0 0 -51
  pick Game; add CSGCombiner3D Yard; only collision; tick 1393 215; disk Garden 7 0.8 0 -0.41 -67 grass.tres; pick Yard; block Porch 1.6 0.1 1.2 0 -0.02 -67.1 planks.tres; pick Game; bring house.tscn; place 0 0 -69
  pick Game; bring lantern.tscn L1; place -1.3 0 -67; twin L2; place 2.6 0 -63.5; twin L3; place -2.4 0 -62.5; pick Game; bring fern_02 Fern; place 1.9 0 -67.3; twin F2; place -2.4 0 -67.4; twin F3; place 3 0 -64.8
  pick Game; bring cog.tscn Cog1; place 0 1.55 -5; twin Cog2; place 0 0 -35.8; twin Cog3; place 4.7 0.8 -51
  pick Game; bring hero.tscn; place 0 0.02 6
  # The rusty robot sleeps in a corner of the maze
  pick Game; bring rusty.tscn; place -4.7 0.02 -46; only prey; node_for 1470 211 Hero; only process; choose 1484 413 5
  add Area3D Touch; only mask; click 1192 307; click 1239 307; still; add CollisionShape3D; only shape; new 1576 211 sphere; put 1480 273 0.7; place 0 0.9 0
  pick Game; add Area3D Below; only mask; click 1192 307; click 1239 307; still; add CollisionShape3D; only shape; click 1470 211; still; three 1210 301 80 1 120; pick Below; place 0 -8 -30
  pick Game; add Area3D Inside; only mask; click 1192 307; click 1239 307; still; add CollisionShape3D; only shape; click 1470 211; still; three 1210 301 2 2 1.4; pick Inside; place 0 1 -69.3
  pick Game; sound Music music.wav -12; plays; pick Game; sound Caught caught.wav -4; pick Game; sound Fire fire.wav -2 3D; plays; place 1.2 0.5 -34.2; pick Game; sound Rain rain.wav -8 3D; plays; place 0 3 -35
  save_as game.tscn; next_scene Game
  # What happens when you fall, when you are caught, and when you step on the plate
  pick Game; add AnimationPlayer Wake; new_move fell 0.5 once; pick Hero; place 0 0.02 6; key_position
  pick Wake; new_move caught 0.5 once; pick Hero; place -1.6 0.1 -33; key_position; pick Rusty; place -4.7 0.02 -46; key_position; only process; key_here 413; call_at 0 Caught play
  pick Wake; new_move wake 0.5 once; pick Rusty; only process; choose 1484 413 1; key_here 413; key ctrl+s; still
  pick Below; connect body_entered Wake play 1 fell; pick Touch; connect body_entered Wake play 1 caught; pick Inside; connect body_entered Next go 1
  editable Maze; pick Plate; connect body_entered Wake play 1 wake; editable House
  local n; for n in 1 2 3; do pick Cog$n; LINE=3 connect body_entered Score advance 1 1.0; LINE=3 connect tree_exiting Score advance 0 1.0; done; key ctrl+s; still
}
buttons() { # buttons Menu Play: this button has the keyboard from the start, so that Return is enough. And it goes on to the next scene
  pick "$1"; add AnimationPlayer Focus; new_move focus 1 once; click 962 707; still; ROW=814 call_at 0 "$2" grab_focus; pick "$2"; LINE=3 connect pressed Next go 0; key ctrl+s; still
}
menu() { # the first picture of the game: the robot on its turntable
  local TAB=762; new_scene Menu; click 762 39; still; bring portrait.tscn; pick Menu; sound Music music.wav -12; plays; pick Menu; add CanvasLayer Screen; label Title "Three Cogs" 110 80 40; only "font color"; tick 1212 297; colour 1487 297 ffd9a0
  pick Screen; button Play 56 84 220; pick Screen; label Help "Arrow keys: walk.   Shift: run." 32 86 860; save_as menu.tscn; next_scene Menu; buttons Menu Play
}
won() { # and the last one: home again, in the room full of light
  local TAB=762; new_scene Won; click 762 39; still; bring room.tscn; pick Won; sound Won won.wav -4; plays; pick Won; add CanvasLayer Screen; label Title "Home again" 100 80 60; only "font color"; tick 1212 297; colour 1487 297 ffd9a0
  pick Screen; button Menu 48 84 760; save_as won.tscn; next_scene Won; buttons Won Menu
}
export_to() { # export_to 1 ~/work/out/linux three-cogs.x86_64: save the whole game for the first kind of computer in the list
  local row=$((284 + 37 * $1)) try end; mkdir -p "$2"
  for try in 1 2 3 4 5; do click 440 $row; still 2; [ "$(import -window root -crop 1x1+330+$row -format '%[fx:mean>0.15]' info:)" = 0 ] || break; done # the chosen line is lighter
  click 908 723; wait_for "Save a File"; click 700 174; key ctrl+a; say "$2"; key Return; still 2; click 720 747; key ctrl+a; say "$3"
  [ "$1" = 2 ] || click 732 781; still; click 990 824 # without the parts for finding mistakes. Godot remembers that
  end=$((SECONDS + 900)); until [ -e "$2/$3" ] && [ -e "$2/${3%.*}.pck" ]; do [ $SECONDS -lt $end ] || break; sleep 1; done; made "$2/$3" "$2/${3%.*}.pck"; steady 30; wait_for "Export"
}
finished() { # two games that start without Godot: a program for Linux, and a web page
  settings; setting "main scene"; click 1130 250; key ctrl+a; say res://menu.tscn; key Return; still; settings_done
  click 213 39; still; click 317 313; wait_for "Export Template Manager"; click 1094 175; wait_for "Select Template File"; click 700 174; key ctrl+a; say /opt/programs; key Return; still 3; click 989 824
  local end=$((SECONDS + 900)); until [ -e ~/.local/share/godot/export_templates/4.8.stable/windows_release_x86_64_console.exe ]; do [ $SECONDS -lt $end ] || { echo "The templates don't come."; exit 1; }; sleep 2; done # the last of them
  steady 60; wait_for "Export Template Manager"; click 799 824; wait_for "Godot Engine"
  click 91 39; still; click 130 181; wait_for Export; click 486 275; still; click 537 398; still; click 486 275; still; click 535 515; still
  export_to 1 ~/work/out/linux three-cogs.x86_64; export_to 2 ~/work/out/web index.html; click 495 723; wait_for "Godot Engine"
}
game() {
  noises; world; menu; won; leads_to menu.tscn game.tscn; leads_to won.tscn menu.tscn; leads_to game.tscn won.tscn
  click 678 39; still; pick Hero; sleep 15; still; shot game
  finished
  # Play it once from the menu to the end. The keys count from the first picture of the game itself, because how long the menu takes to go away isn't always the same
  open game.tscn 851; pick Game; TAB=762 watch; open menu.tscn 851; rm -f ~/work/out/Game.txt; play; until_frame 24; until [ -e ~/work/out/Game.txt ]; do [ "$(frames)" -lt 200 ] || { echo "The game doesn't start."; exit 1; }; key Return; sleep 0.3; done; FROM=$(frames)
  drive <<'E'
11 Up shift
643 Up Right shift
679 Up shift
696 Up Right shift
732 Up shift
798 Up Right shift
833 Up shift
896 Up Right shift
932 Up shift
994 Up Right shift
1029 Up shift
1047 Up Left shift
1083 Up shift
1250
E
  until_frame $((FROM + 1300)); echo "The game starts with picture $FROM."; filmed game; FROM=""; measure game
  mkdir -p ~/work/out/project; cp $G/*.tscn $G/*.tres $G/*.gd $G/project.godot $G/export_presets.cfg ~/work/out/project/
}
