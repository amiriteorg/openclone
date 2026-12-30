# The steps in Inkscape 1.4.4 and Scribus 1.6.7, one function for each job. scripts/try/hand.sh has the commands used here.
# Points are places on the screen, 1600 by 1000. Numbers in millimetres are the plan's, from badge.py.
IN=~/work/in OUT=~/work/out

till() { # wait for a window. Without it the steps make no sense, so stop
  local i; for i in $(seq "${2:-30}"); do windows | grep -q "$1" && { sleep 0.5; steady 20; return; }; sleep 1; done
  echo "The window \"$1\" didn't open."; exit 1
}
gone() { # wait until it is closed
  local i; for i in $(seq "${2:-60}"); do windows | grep -q "$1" || { sleep 0.5; steady 20; return; }; sleep 1; done
  echo "The window \"$1\" didn't close."; exit 1
}
number() { click "$1" "$2"; key ctrl+a; say "$3"; key Tab; }  # type into a number field
place() { number 573 106 "$1"; number 712 106 "$2"; number 857 106 "$3"; number 1041 106 "$4"; sleep 0.5; }  # left, top, width and height of what is selected
page() { key ctrl+shift+d; till "Document Properties"; number 650 350 "$1"; number 650 388 "$2"; steady 10; click 1072 187; gone "Document Properties"; }  # its size

start() { # an Inkscape that has never been used, with an empty page of 100 by 100 millimetres
  pkill -f 'Inkscape/usr/bin/inkscape'; sleep 2; rm -rf ~/.config/inkscape ~/.cache/inkscape ~/.local/share/recently-used.xbel
  app ~/Inkscape/AppRun; sleep 3; steady 60
  click 1099 801; steady 20; click 812 413; steady 10; click 471 801; click 1063 801; till "New document" 60; big; steady 20
  page 100 100
  key ctrl+shift+p; till "Preferences"; click 578 301; steady 5; click 1248 144; gone "Preferences"  # measure shapes, not the thickness of their lines
  key 5; steady 10
}
bring() { key ctrl+i; till "Select file"; say "$1"; sleep 0.5; key Return; sleep 2; steady 20; click 943 610; sleep 2; steady 20; }  # a picture, put into the file
save() { rm -f "$OUT/$1"; key ctrl+shift+s; till "Select file to save"; key ctrl+a; say "$OUT/$1"; sleep 0.5; key Return; gone "Select file to save"; made "$OUT/$1"; }

trace() { # the pencil lines become shapes, and the photo goes away
  start; bring "$IN/sketch.jpg"; place 0 0 100 100; steady 10
  key shift+alt+b; steady 30
  number 1525 279 0.55; number 1525 364 100; steady 30; shot trace-before  # darker than 0.55 counts as pencil, and spots of up to 100 points are dirt
  click 1382 901; sleep 2; steady 60; key exclam Delete; steady 20; shot trace-after  # "!" selects everything else, which is the photo
  save trace.svg
}
