# What a person does at the desk. Every command that desk.py runs can use these. Points are screen points, 1600 by 1000.
key() { xdotool key --clearmodifiers --delay 40 "$@"; sleep 0.3; }            # key ctrl+o Return
say() { xdotool type --clearmodifiers --delay 20 -- "$1"; sleep 0.3; }        # say "some words"
at() { xdotool mousemove "$1" "$2"; sleep 0.15; }
click() { at "$1" "$2"; xdotool click "${3:-1}"; sleep 0.4; }                 # click 100 200, or click 100 200 3 for the right button
twice() { at "$1" "$2"; xdotool click --repeat 2 --delay 80 1; sleep 0.4; }
drag() { # drag 100 200 300 400, slowly enough for the program to follow
  at "$1" "$2"; xdotool mousedown 1; sleep 0.15
  local i; for i in 1 2 3 4 5 6 7 8 9 10; do
    xdotool mousemove $(($1 + ($3 - $1) * i / 10)) $(($2 + ($4 - $2) * i / 10)); sleep 0.03
  done
  sleep 0.15; xdotool mouseup 1; sleep 0.4
}
wheel() { at "$1" "$2"; xdotool click --repeat "$4" --delay 60 "$([ "$3" = up ] && echo 4 || echo 5)"; sleep 0.3; } # wheel 500 500 up 3
pen() { cat > /run/desk/pen; sleep 0.5; }                                     # lines of "x y pressure" come in, an empty one lifts the pen
big() { wmctrl -r :ACTIVE: -b add,maximized_vert,maximized_horz; sleep 0.8; } # fill the screen with the window in front
windows() { wmctrl -l | cut -d' ' -f5-; }
front() { wmctrl -a "$1"; sleep 0.4; }                                        # front "part of a title"
steady() { # wait until the screen stops changing, for at most so many seconds
  local a b end=$((SECONDS + ${1:-30})); a=$(import -window root rgb:- | md5sum)
  while [ $SECONDS -lt $end ]; do
    sleep 1; b=$(import -window root rgb:- | md5sum); [ "$a" != "$b" ] || return 0; a=$b
  done
  echo "The screen still changes."
}
app() { # app /path/to/program file …: start it and leave it running
  (setsid "$@" > /tmp/app.log 2>&1 &); sleep 1
}
shot() { mkdir -p ~/work/out/shots; import -window root -quality 92 ~/work/out/shots/"$1".jpg; } # shot cut-out: a picture of the screen, to show
