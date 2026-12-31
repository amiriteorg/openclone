# Not one of the ten jobs: what the article gives a beginner to do, a ball that knocks a wall over. Exactly by its
# sentences, from the first screen of a Godot that nobody has used before.
pull() { # pull 800 424 800 350: an arrow, with Ctrl held, so that the thing moves by a whole metre
  at "$1" "$2"; still; xdotool keydown ctrl; sleep 0.2; xdotool mousedown 1; sleep 0.3
  local i; for i in {1..12}; do xdotool mousemove $(($1 + ($3 - $1) * i / 12)) $(($2 + ($4 - $2) * i / 12)); sleep 0.1; done
  sleep 0.4; xdotool mouseup 1; sleep 0.2; xdotool keyup ctrl; still
}
make() { key ctrl+a; wait_for "Create New Node"; say "$1"; still; key Return; wait_for "Godot Engine"; steady 20; } # make csgbox: below what is selected
line() { click 100 "$(row "$1")"; still; }                                            # a line of the list on the left
copy() { key ctrl+d; still; }

first() {
  # A new project
  app ~/godot/Godot_v4.8-stable_linux.x86_64; wait_for "Project Manager"; click 502 528; wait_for "Create New Project"; click 900 723
  wait_for "New Game Project"; steady 60; click 152 213; steady 20
  # The floor
  make csgbox; put 1360 244 20; put 1540 244 20; click 1466 505; still
  # One block
  line 1; make node3d; key F2; say Tower; key Return; still; make rigid; make mesh; line 4; make collisionshape
  # A tower, and a wall
  line 4; wheel 800 560 down 7; still; pull 800 424 800 374; copy; pull 800 374 800 323; copy; pull 800 323 800 268; copy; pull 800 268 800 211; copy; pull 800 211 800 152
  line 3; copy; pull 917 572 970 586; copy; pull 970 586 1025 600; copy; pull 1025 600 1082 615; copy; pull 1082 615 1141 630
  # The ball
  line 1; make rigid; make mesh; click 1576 234; still; click 1483 368; steady 20; put 1490 464 1; put 1490 495 2
  click 1483 650; still; click 1478 707; steady 20; wheel 1420 700 down 3; still; click 1375 611; steady 10; click 1515 637; steady 10; click 1330 167; still; key Return; still
  click 100 480; still; make collisionshape; click 1576 215; still; click 1437 332; steady 10; put 1490 275 1
  # The push
  click 100 456; still; put 1480 214 20; click 1375 671; still; click 1362 380; still; put 1545 434 -20; put 1372 846 2; put 1458 846 3; put 1545 846 9
  # Light, and a camera that looks at the middle of the wall
  click 894 112; still; put 860 379 150; click 792 616; steady 10; click 894 112; still; click 1032 616; steady 10
  click 933 400; still; key f; still; wheel 800 560 down 9; still; line 1; make camera3d; click 353 159; still; click 424 957; steady 10; shot first
  # Play
  click 1409 39; wait_for "Please Confirm"; click 955 530; wait_for "Save"; key Return; wait_for "node_3d"; sleep 12; shot first-played; key F8; still
}
first_film() { # the same wall again, picture by picture, for the article
  settings; setting movie; click 946 491; still; key ctrl+a; say /home/person/work/out/film/all.png; key Return; still; put 936 551 24; settings_done
  click 1574 39; still; click 1460 71; still; click 840 39; still; click 1107 112; still; click 678 39; still
  play; until_frame 110; filmed first; cp ~/new-game-project/node_3d.tscn ~/work/out/first.tscn
}
