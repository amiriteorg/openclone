# The ten Substance Painter jobs in ArmorPaint, built from its source of 22 December 2026. The points are screen points on a desk of 1600 by 1000, docs/trying.md explains it.
# Each job starts with "start". They pass a project on: bake, material, wear, and from there paint, later and export_. sign, line and mend are in armorpaint-more.sh.

here=/home/person/work RESTLESS=1    # it draws its window all the time
# It looks at the mouse and the keyboard once for each picture that it draws, and loses what was over before that. How long a picture takes depends on the
# machine and on what else runs there. So every pause here lasts until it has drawn four more, and every key and button stays down as long. Four, because
# three can be ready and waiting (GPU_FRAMEBUFFER_COUNT in its source). With one, it lost a letter in each of four long names on a busy machine.
xset r off                           # a key that stays down longer must not repeat itself
sleep() { command sleep "$1" & case $(xdotool getwindowfocus getwindowname 2>/dev/null) in *ArmorPaint*) drawn 4 || [ $? = 3 ] || exit 1 ;; esac; wait $!; }
key() { local k; for k in "$@"; do xdotool keydown "$k"; sleep 0.05; xdotool keyup "$k"; sleep 0.05; done; sleep 0.2; }
type_() { drawn 4 "$1" || exit 1; sleep 0.4; }
click() { slow "$@"; }
wheel() { # one step for each picture, because two in the same one count as one
  at "$1" "$2"; local i; for ((i = 0; i < $4; i++)); do xdotool click "$([ "$3" = up ] && echo 4 || echo 5)"; sleep 0.05; done; sleep 0.3
}
slow() { at "$1" "$2"; sleep 0.2; xdotool mousedown "${3:-1}"; sleep 0.25; xdotool mouseup "${3:-1}"; sleep 0.4; }    # a click that is long enough for it
link() { # a slow drag: from the output of a node to an input, or a border of the window
  at "$1" "$2"; sleep 0.2; xdotool mousedown 1; sleep 0.25
  local i; for i in 1 2 3 4 5; do xdotool mousemove $(($1 + ($3 - $1) * i / 5)) $(($2 + ($4 - $2) * i / 5)); sleep 0.08; done
  sleep 0.25; xdotool mouseup 1; sleep 0.4
}
turn() { # turn x y x y: drag with the middle button, which turns the robot
  at "$1" "$2"; xdotool mousedown 2; sleep 0.2
  local i; for i in 1 2 3 4 5 6 7 8 9 10; do xdotool mousemove $(($1 + ($3 - $1) * i / 10)) $(($2 + ($4 - $2) * i / 10)); sleep 0.05; done
  sleep 0.2; xdotool mouseup 2; sleep 0.4
}
move() { xdotool keydown shift; sleep 0.2; turn "$@"; xdotool keyup shift; sleep 0.3; }                    # the same with Shift: move the robot
number() { slow "$1" "$2"; sleep 0.4; key ctrl+a; type_ "$3"; key Return; sleep 0.6; }                     # a number in a slider
choose() { slow "$1" "$2"; sleep 0.5; type_ "$3"; key Return; sleep 0.7; steady 5; }                       # a list with a search field

start() { # a fresh start, without its settings
  pkill -x ArmorPaint; command sleep 1; rm -rf ~/.local/share/ArmorPaint ~/program/paint/build/out/data/config.json
  cd ~/program/paint/build/out; app ./ArmorPaint; cd
  sleep 3; steady 30; xdotool search --name ArmorPaint windowactivate; at 640 890; sleep 1; padding=
  key ctrl+k; sleep 1; steady 5                                                    # Preferences
  click 478 584; sleep 0.7; click 579 383; sleep 1                                 # Plugins: bake_maps, which comes with it and is off
  click 478 487; sleep 0.7; click 636 293; sleep 0.7; click 593 371; sleep 0.7     # Keymap: the one of Blender, because this desktop keeps Alt and the mouse for itself
  click 1144 255; sleep 0.7; steady 5
}
pick() { # its own file window: pick folder/ x y. Return in the path field would close the window, so click beside it
  sleep 1; steady 5; click 800 313; key ctrl+a; type_ "$1"; click 640 719; sleep 1; steady 5
  [ -z "$2" ] || { click "$2" "$3"; sleep 0.3; }
  click 1080 719; sleep 1.5; steady 10
}
save_to() { # the same window for saving: save_to folder/ name
  sleep 1; steady 5; click 800 313; key ctrl+a; type_ "$1"; click 640 719; sleep 0.5; steady 5
  [ -z "$2" ] || { key ctrl+a; type_ "$2"; }
  click 1090 719; sleep 1.5; steady 20
}
project() { key ctrl+o; pick $here/out/projects/"$1"/ 491 370; sleep 2; steady 30; }   # open a project. Each has its own folder, so it is always the first file
keep() { mkdir -p ~/work/out/projects/"$1"; key ctrl+shift+s; save_to $here/out/projects/"$1"/ "$1"; made $here/out/projects/"$1"/"$1".arm; }
robot() { key ctrl+i; pick $here/in/ 899 370; click 762 483; sleep 0.5; click 870 573; sleep 2; steady 20; }     # robot.fbx, Split By: Material
nearer() { move 640 300 640 500; [ "$1" = 0 ] || wheel 640 700 up "${1:-3}"; steady 10; }          # it looks at the feet after opening
maps() { # maps folder name preset [size, or same]: export the textures, one set for each part. The size here is also the size of the layers in the project
  mkdir -p "$1"; key ctrl+shift+e; sleep 1.5; steady 5; local y=505                # one line lower than at first, because of the size of our own
  case "$4" in
    same) y=475 ;;
    ?*) y=475; slow 640 415; sleep 0.5; type_ "$4"; steady 240; key Return; sleep 1; steady 240 ;;
  esac
  choose 640 $y "Per O"; steady 20; [ -z "$4" ] || choose 640 $y "Per O"; steady 20; choose 900 $y "$3"; steady 20; [ -n "$padding" ] || slow 822 $((y + 30)); padding=on
  shot "${5:-export-window}"; slow 950 $((y + 60)); sleep 1; save_to "$1" "$2"; sleep 3; steady 120
  made "$1"robot_{rubber,steel,tin}_
}
size() { # Layers, Edit: 1024 points. The list ends at 2048, smaller is Custom
  slow 1470 65; sleep 0.5; slow 1363 113; sleep 0.5; type_ C; steady 60; key Return; sleep 1; number 1363 142 1024; steady 20; number 1363 170 1024; steady 20; key Escape; sleep 0.5
}
new_() { slow 1332 65; sleep 0.5; slow 1396 "$1"; sleep 1; steady 5; }             # Layers, New: 85 is a paint layer, 113 a fill layer with the chosen material
owner() { slow 1529 "$1"; sleep 0.7; slow 1529 $(($1 + $2)); sleep 1; steady 5; }  # which part the layer in this row belongs to: 78 rubber, 104 steel, 130 tin

open_() {
  start; key ctrl+i; pick $here/in/ 1001 370; click 870 543; sleep 2; steady 20    # robot.glb
  nearer 0; click 1387 35; at 1200 300; steady 5; shot open                        # Meshes: one mesh. It doesn't look at the materials of a GLB
  start; robot; nearer 0; click 1387 35; at 1200 300; steady 5; shot open-fbx-1    # one mesh for each material
  click 1330 35; new_ 85; owner 110 130; new_ 85; owner 110 104; new_ 85; owner 110 78; at 1200 300; steady 5; shot open-fbx    # and layers for each of them
  start; key ctrl+i; pick $here/in/ 491 370; click 870 543; sleep 3; steady 20     # robot-bare.glb
  click 885 553; sleep 3; steady 30                                                # it asks by itself: Unwrap
  nearer 0; click 1399 65; sleep 1.5; steady 5; slow 1076 65; sleep 0.5; slow 1092 85; sleep 0.5; key Escape; at 560 200; steady 5; shot open-bare   # 2D View, Edit, UV Map
  slow 23 33; sleep 0.7; slow 60 322; sleep 1; slow 293 378; sleep 1.5             # File, Export, Mesh
  choose 700 485 glb; slow 905 575; save_to $here/out/ open-bare
  made $here/out/open-bare.glb
}

part() { # save one of the three parts by itself, by its row: part 266 tin
  click 1420 "$1"; sleep 0.5; click 1420 "$1" 3; sleep 1; click 1248 $(($1 + 26)); sleep 1.5; click 903 544; save_to $here/out/parts/ "$2.obj"
}
one() { key ctrl+i; pick $here/out/parts/ "$1" 370; click 640 482; sleep 0.5; click 870 543; sleep 2; steady 15; }    # open one part: 491 rubber, 593 steel, 695 tin
grow() { # push its surface outwards by about 3 cm: Meshes, Modifiers, Displace
  click 1387 35; sleep 1; click 1420 110 3; sleep 1; click 1250 355; sleep 1; click 1015 467; sleep 1.5; drag 1160 543 1128 543; sleep 0.5; click 1063 572; sleep 2; steady 10
}
bake_window() { click 1450 605; sleep 2; steady 20; }
bake_setup() { # Plugins, Bake Mesh Maps: the fine robot, all maps but thickness and position, 2048 points
  click 1463 515; sleep 1; bake_window; click 263 555; sleep 0.5; click 663 585; pick $here/in/ 695 370; steady 20
  bake_window; click 263 465; click 263 345; click 493 375; click 493 285
  click 328 185; sleep 0.7; click 400 288; sleep 0.7; click 280 "$2"; sleep 0.7; click 280 185; sleep 0.7
  click 663 735; pick "$1"; steady 10                                              # the window closes itself after each file
}
bake_part() { # bake_part name distance
  bake_window; click 400 705; key ctrl+a; type_ "$1"; number 900 751 "$2"; steady 20; click 1073 815; sleep 3; steady 240; click 1340 162; sleep 1; steady 5
}
bakes() { # it bakes all parts into one square, so each part has to come alone. And it looks for the nearest surface, not the outer one, so rivets and slits get
  # lost. When the light robot is a little fatter, they come out. So tin and rubber are baked twice
  mkdir -p ~/work/out/parts ~/work/out/maps; click 1387 35; sleep 1; part 266 tin; part 214 steel; part 162 rubber
  one 695; bake_setup $here/out/maps/ "$1"; bake_part tin 0.02; grow; bake_part tin_fine 0.035
  one 593; bake_part steel 0.02; one 491; bake_part rubber 0.02; grow; bake_part rubber_fine 0.035
}
node() { # node name x y: a node from the search, with its upper left corner here. With Down it takes the second name in the list
  steady 10; slow 981 65; sleep 0.5; type_ "$1"; [ -z "$4" ] || key "$4"; key Return; sleep 0.8; slow "$2" "$3"
}
picture() { node "image tex" "$1" "$2"; choose $(($1 + 60)) $(($2 + 101)) "$3"; }  # a node with one of the baked maps
wide() { click 1399 545; sleep 1.5; steady 5; link 656 600 520 600; steady 5; }    # open the node editor and give it more room
narrow() { link 520 600 656 600; click 1399 545; sleep 1; steady 5; }
material_() { click 1332 545; sleep 1; steady 5; link 1080 257 1230 257; }         # a new material, with its last node at the right
shade() { picture 925 260 "$1"; link 1065 305 1163 340; }                          # the baked shadows go to Occlusion
relief() { # relief tin 0.55 0.4: the plain bake, and the small things of the second one on top, but not at the rounded edges, where the first one is right
  picture 725 280 "$1_normal"; node "normal map" 725 480 Down; node "mix normal" 925 480
  picture 535 480 "$1_fine_normal"; picture 535 660 "$1_curvature"; node "map range" 725 660
  link 675 525 725 581; link 675 705 725 761; link 865 705 725 553; link 865 525 925 608; link 865 325 925 581; link 1065 525 1163 424
  slow 740 732; number 795 789 "$2"; number 795 817 "$3"; slow 560 920
}

bake() {
  start; robot; bakes 362
  robot; click 1338 515; sleep 1; click 1330 35; sleep 1                           # the light robot again, and the tabs Materials and Layers
  slow 1412 600; local i; for i in 1 2 3 4 5; do key Delete; sleep 0.7; done; steady 5    # five materials that it made while baking
  size
  wide; material_; relief tin 0.55 0.4; shade tin_fine_ao; new_ 113; owner 110 130
  material_; picture 925 480 steel_normal; link 1065 525 1163 424; shade steel_ao; new_ 113; owner 110 104
  material_; relief rubber 0.35 0.28; shade rubber_fine_ao; new_ 113; owner 110 78
  narrow; nearer; at 1200 300; steady 10; shot bake; keep bake; maps $here/out/bake/ robot generic
}

colour() { # the colour field of a node, by its code
  slow "$1" "$2"; sleep 0.6; slow $(($1 + 90)) $(($2 + 158)); slow $(($1 + 45)) $(($2 + 188)); key ctrl+a; type_ "$3"; key Return; sleep 0.5; key Escape; sleep 0.5; at 560 920; sleep 0.3
}
only_relief() { # the layer in this row gives nothing but shadows and relief: its menu, without base colour, opacity, roughness and metallic
  slow 1410 "$1" 3; sleep 1; slow 1225 $(($1 + 357)); slow 1320 $(($1 + 357)); slow 1225 $(($1 + 413)); slow 1320 $(($1 + 413)); key Escape; sleep 0.5; at 560 920; steady 5
}
painted_metal() { # two tones of the colour, and a gloss that isn't the same everywhere, from the noise that comes with the program
  node "texture coord" 535 300; node noise 725 300; node "mix color" 925 300; node noise 725 640; node "map range" 925 640
  colour 1055 485 "$1"; colour 1055 513 "$2"
  link 675 429 725 485; link 865 345 925 457; link 1065 345 1163 284; link 675 429 725 825; link 865 685 925 741; link 1065 685 1163 368
  number 795 513 3; number 795 541 4; number 795 853 12; number 795 881 6; number 995 825 0.22; number 995 853 0.5; slow 560 920
}
brushed_steel() { # a noise that is squeezed 45 times in one direction
  node "texture coord" 535 300; node mapping 725 300; number 795 732 2; number 795 762 2; number 795 792 90; slow 560 920
  node noise 925 300; node "map range" 925 660; node "mix color" 535 540; colour 665 725 8f9194; colour 665 753 d0cfcb
  link 675 429 725 372; link 865 345 925 485; link 1065 345 925 761; link 1065 705 1163 368; link 1065 345 535 697; link 675 585 1163 284
  number 995 513 3; number 995 541 5; number 995 845 0.18; number 995 873 0.5; number 1230 396 1; slow 560 920
}
rubber_with_grain() { # cells, pressed into the surface: rubber_with_grain 25
  node "texture coord" 535 300; node voronoi 725 300; node bump 925 300; colour 1285 284 1a1b1d
  link 675 429 725 513; link 865 345 925 457; link 1065 345 1163 424; number 795 541 "$1"; number 995 401 0.4; number 1230 368 0.75; slow 560 920
}

material() {
  start; project bake; only_relief 110; only_relief 162; only_relief 214; wide
  slow 1410 266; material_; painted_metal b8401c d2602c; new_ 113; owner 266 130
  slow 1410 318; material_; brushed_steel; new_ 113; owner 318 104
  slow 1410 370; material_; rubber_with_grain 25; new_ 113; owner 370 78
  narrow; wheel 640 700 down 2; move 640 340 640 300; at 1200 300; steady 10; shot material-1        # a project opens in the view it was saved in
  wide; slow 1341 682; sleep 1; colour 1055 485 0f6a70; colour 1055 513 1c8a88; steady 10; shot material-2      # another colour, in the material that lies there already
  slow 1485 682; sleep 1; number 795 541 60; slow 560 920; steady 10; shot material-3                           # and a finer grain
  narrow; at 1200 300; steady 10; shot material; keep material; maps $here/out/material/ robot generic
}

edges() { # edges tin_fine_cavity: bare metal where the map of corners is light, broken up by a noise
  colour 1285 284 c9c3b6; number 1230 368 0.33; number 1230 396 1
  picture 535 280 "$1"; node "texture coord" 535 480; node noise 725 480; node "mix color" 925 280; node "map range" 925 560
  link 675 325 925 465; link 675 609 725 665; link 865 525 925 493; link 1065 325 925 661
  number 795 693 9; number 795 721 7; number 795 749 0.65; number 995 437 0.5
  slow 940 632; number 995 689 0.7; number 995 717 0.75; slow 560 920; link 1065 605 1163 312
}
dirt() { # dirt tin_fine 3a2614: dirt where the baked shadows are dark and the corners go inwards
  colour 1285 284 "$2"; number 1230 368 0.9
  picture 535 280 "$1_cavity"; picture 535 460 "$1_ao"; node "texture coord" 535 640; node noise 725 560; node "mix color" 725 280; node "mix color" 925 280; node "map range" 925 560
  link 675 325 725 465; link 675 505 725 493; link 865 325 925 465; link 675 769 725 745; link 865 605 925 493; link 1065 325 925 661
  number 795 773 7; number 795 801 6; number 995 437 0.3
  slow 940 632; number 995 689 0.62; number 995 717 0.42; number 995 773 0.84; slow 560 920; link 1065 605 1163 312
}
rubbed() { # bare metal for the brush, with holes in it from a noise
  colour 1285 284 c9c3b6; number 1230 368 0.33; number 1230 396 1
  node "texture coord" 535 480; node noise 725 480; node "map range" 925 480
  link 675 609 725 665; link 865 525 925 581; number 795 693 14; number 795 721 7; number 795 749 0.65
  slow 940 552; number 995 609 0.36; number 995 637 0.46; slow 560 920; link 1065 525 1163 312
}

no_gutter() { # Preferences, Usage, Dilate Radius 0. With the 2 it starts with, the program copies pixels past the edges of the pieces after every change, and with half
  # transparent layers for one part each, that leaves coloured stripes. "Padding" in the export window does the same over 256 points, and spoils the other parts
  key ctrl+k; sleep 1; steady 5; click 473 357; sleep 0.7; number 860 328 0; click 1144 255; sleep 0.7; steady 5; padding=off
}

again() { number 995 "$1" "$2"; slow 560 920; steady 10; }    # changes one number of the open material a little. The layer is then drawn anew, without the stripes that
                                                              # stay behind from the moment before it belonged to one part

gltf_preset() { # Export, Presets, New: it has presets for Unreal, Unity and others, but not for glTF. The same as for Unreal, with the green of the relief the other way up,
  # and the painted height in a picture of its own, because the relief that it exports leaves that out
  key ctrl+shift+e; sleep 1.5; steady 5; slow 630 345; slow 928 415; sleep 1; steady 5; slow 650 515; key ctrl+a; type_ gltf; slow 897 515; sleep 1; steady 5
  picture_of 515 nor nor_r nor_g nor_b; picture_of 545 orm occ rough metal; picture_of 575 height height height height; shot export-preset; key Escape; sleep 1; steady 5
}
picture_of() { # picture_of y name red green blue: one more picture, in the row at this height
  slow 543 "$1"; sleep 0.7; steady 5; slow 543 "$1"; key ctrl+a; type_ "$2"; key Return; sleep 0.5; choose 643 "$1" "$3"; choose 743 "$1" "$4"; choose 843 "$1" "$5"
}

wear() {
  start; project material; no_gutter; wide
  slow 1410 370; material_; dirt rubber_fine 6f5f4a; new_ 113; owner 370 78; again 773 0.85      # dust on the rubber
  slow 1410 318; material_; dirt steel 2b1e13; new_ 113; owner 318 104; again 773 0.85          # dirt on the steel
  slow 1410 266; material_; edges tin_fine_cavity; new_ 113; owner 266 130; again 717 0.74  # bare metal on the tin, and dirt over it
  material_; dirt tin_fine 3a2614; new_ 113; owner 266 130; again 773 0.85
  material_; rubbed; new_ 85; owner 266 130                                        # and an empty layer, to paint on
  narrow; wheel 640 700 up 5; click 19 102; number 52 65 0.16; steady 10
  printf '%s\n' "706 494 0.4" "715 503 0.7" "704 512 0.9" "718 519 1" "702 528 1" "720 533 1" "696 540 0.9" "722 545 1" "690 550 0.7" "716 556 0.8" "704 560 0.4" "" | pen; steady 10    # one spot by hand, at the corner of the plate
  at 1200 300; steady 10; shot wear; keep wear; maps $here/out/wear/ robot generic
  wide; slow 1412 765; sleep 1; number 995 689 0.61; number 995 717 0.65; slow 560 920; steady 10; shot wear-knobs    # more: in the material of the edges
  slow 1485 765; sleep 1; number 995 689 0.72; number 995 717 0.52; number 995 773 1; slow 560 920                    # and in the dirt
  narrow; at 1200 300; steady 10; shot wear-more; maps $here/out/wear-more/ robot generic
}

front_view() { at 1100 500; key 1; steady 5; move 1100 350 1100 580; }            # 1 is the front. It looks at the feet, so move the robot down
view_as() { at 1100 500; key ctrl+m; sleep 0.7; key "$1"; sleep 1; steady 5; }     # Mode: b only the colour, l lit

paint() {
  start; project material; padding=off; slow 1410 266; wide; material_; colour 1285 284 ff0000; new_ 85; owner 266 130; narrow; front_view; wheel 1100 500 up 6; steady 5
  view_as b; click 19 102; number 52 65 0.4; at 1200 300; steady 5
  { for i in $(seq 0 48); do echo "$((520 + 6 * i)) 670 $(awk "BEGIN{print 0.05 + 0.95 * $i / 48}")"; done; echo; } | pen; at 1200 300; steady 10; shot paint-pressure
  at 1100 500; key ctrl+z; steady 5; view_as l; wide; colour 1285 284 f4e4bc; number 1230 368 0.12; number 1230 480 0.5; narrow      # cream enamel, glossier than the tin and thick
  number 52 65 0.1; number 545 65 0.4; at 1200 300; steady 5                       # a small brush. Soft at the edge, because the thickness only shows where it changes
  awk 'BEGIN { for (i = 0; i <= 72; i++) { t = 3.14159 + i * 6.28318 / 72; print 663 + 3.5 * 16 * sin(t)^3, 662 - 3.5 * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)), 0.4 + 0.4 * sin(t)^2 }; print "" }' | pen; steady 10     # a heart
  turn 1000 500 1095 500; steady 5
  awk 'BEGIN { for (i = 0; i <= 72; i++) { t = i * 6.28318 * 2.25 / 72; print 550 + i * 2.6, 402 + 46 * (i / 72)^2 + (21 - i / 5) * sin(t), 0.35 + 0.35 * sin(t)^2 }; print "" }' | pen; steady 10      # and a wave round the head, across the seam between two pieces
  turn 1095 500 1070 500; wheel 1100 500 up 2; view_as h; view_as l; at 1200 300; steady 10; shot paint     # the thickness shows after changing the view once
  keep paint; gltf_preset; maps $here/out/paint/ robot gltf
}

later() {
  start; project paint; no_gutter; wide; slow 1341 682; sleep 1                    # the project from before, opened again. The paint of the tin is under everything on it
  colour 1055 485 c8811a; colour 1055 513 e3a02c; narrow; at 1200 300; steady 10; shot later; maps $here/out/later-1024/ robot generic
  maps $here/out/later-4096/ robot generic 40 later-export
  at 1200 300; steady 60; shot later-4096
}

export_() {
  start; project wear; no_gutter; gltf_preset; at 1200 300; steady 10; shot export-view
  maps $here/out/export-unreal/ robot unreal 40 export; maps $here/out/export-gltf/ robot gltf same export-gltf
  at 1200 300; steady 60; shot export-view-4096
}
