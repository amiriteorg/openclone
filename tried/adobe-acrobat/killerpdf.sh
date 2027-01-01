# The steps in KillerPDF 2.0.2, one function for each step of the plan. scripts/try/hand.sh has the commands used here.
# Points are places on the screen, 1600 by 1000.
IN=/home/person/work/in OUT=/home/person/work/out

begin() { # a KillerPDF that has never been used, with one file
  local old; for old in $(pgrep -x KillerPDF); do kill -9 "$old"; done; sleep 2   # without -9 it first asks whether to save
  rm -rf ~/.config/KillerPDF ~/.local/share/KillerPDF; language "${LANGUAGE:-eng-best}"
  app ~/program/AppRun; steady 40; big; steady 20; home; load "$1"
}
language() { # language eng: what it downloads when it reads English for the first time. "eng-best" is the one for the box Use High Quality Models
  # There is no network here, so the same file is put where the download would put it.
  mkdir -p ~/.local/share/KillerPDF/tessdata; cp "/opt/programs/$1.traineddata" ~/.local/share/KillerPDF/tessdata/eng.traineddata
}
till() { # wait for a window. Without it the steps make no sense, so stop
  local i; for i in $(seq "${2:-30}"); do windows | grep -q "$1" && { sleep 0.5; steady 20; return; }; sleep 1; done
  echo "The window \"$1\" didn't open."; exit 1
}
gone() { # wait until it is closed
  local i; for i in $(seq "${2:-30}"); do windows | grep -q "$1" || { sleep 0.5; steady 30; return; }; sleep 1; done
  echo "The window \"$1\" didn't close."; exit 1
}
home() { wmctrl -r "KillerPDF" -e 0,0,0,1600,1000; sleep 0.5; steady 20; }   # its own window moves aside when another one opens
name() { click 680 676; key ctrl+a; say "$2"; key Return; gone "$1"; home; }   # name "Save PDF as" file.pdf: fills in the window that asks for a file
load() { click 92 56; till "Open PDF"; name "Open PDF" "$1"; }
as() { key ctrl+shift+s; till "Save PDF as"; name "Save PDF as" "$1"; made "$1"; }
sheet() { click 78 $((5 + 195 * $1)); steady 10; }   # sheet 3: shows that sheet in its full height

# --- Two crooked scans ---
straight() { # the recipe card lies upside down, so turn it first. Then both sheets at once
  sheet 2; key ctrl+r; steady 10; key ctrl+r; steady 10; sheet 1; key alt+shift+s; steady 30
}
readable() { # readable file.pdf: read the words and lay them under the picture, where nobody sees them
  click 214 56; steady 5; click 435 110; till "Save Searchable PDF"; click 680 676; key ctrl+a; say "$1"; key Return; made "$1"; steady 30; shot "$2"
}
scan() { begin $IN/scans.pdf; shot scan-before; straight; shot scan-after; readable $OUT/scans.pdf scan-read; }
quick() { LANGUAGE=eng begin $IN/scans.pdf; straight; readable $OUT/scans-quick.pdf quick; }   # the same, with what it takes by itself
crooked() { begin $IN/scans.pdf; sheet 2; key ctrl+r; steady 10; key ctrl+r; steady 10; readable $OUT/scans-crooked.pdf crooked; }   # and without making them straight

# --- Four sheets in one file ---
together() {
  begin $OUT/scans.pdf; click 421 56; till "Merge files"; click 939 311; till "Select PDF to merge"
  click 680 676; say $IN/order.pdf; key Return; gone "Select PDF to merge"; shot together; click 1049 718; gone "Merge files"; steady 30
  key ctrl+s; till "Save PDF as"; name "Save PDF as" $OUT/together.pdf; made $OUT/together.pdf
}

# --- The typing mistake: Jiont ---
mistake() {
  begin $OUT/together.pdf; sheet 3; click 755 56; steady 5; shot mistake-before; click 862 268; steady 10
  key Home; xdotool key --repeat 44 --delay 20 Right; key shift+Right shift+Right; say oi; shot mistake; click 1400 700; steady 20; click 718 56; shot mistake-after
  as $OUT/mistake.pdf
}

# --- The secret ---
mark() { # every place that the search finds, and two that only an eye finds
  sheet 1; click 1326 56; steady 10
  click 1051 98; till "Find Text to Redact"; click 800 420; key ctrl+a; say "marmalade"; click 947 471; steady 15; shot "$1-hits"
  click 907 788; gone "Find Text to Redact"; home
  sheet 3; shot "$1-found"; drag 897 764 1050 808; steady 10   # the word in the picture of the label
  sheet 2; drag 776 652 938 700; steady 10; shot "$1-hand"     # the handwriting
  click 1545 98; till "Finish redaction"; shot "$1-finish"
}
bars() { # only the bars, and nothing else is cleaned
  begin "$1"; mark "$2"; click 884 660; steady 20; shot "$2-warning"; click 928 570; steady 10; home; as "$3"; sheet 3; shot "$2-bars"
}
clean() { # clean FILE SHOT NEW [boxes that are not ticked: 455 form fields, 477 hidden layers]: everything that it offers
  local file=$1 shot=$2 new=$3 box; shift 3; begin "$file"; mark "$shot"; for box; do click 596 "$box"; done; shot "$shot-ticks"; click 971 660; sleep 2; steady 30
  windows | grep -q "Save PDF as" || { shot "$shot-refused"; echo "It doesn't clean this file."; return; }
  name "Save PDF as" "$new"; made "$new"; steady 20; sheet 3; shot "$shot-clean"
}
# The same file as the other three programs get, in three ways
same_bars() { bars $IN/before.pdf same $OUT/same-bars.pdf; }
same_all() { clean $IN/before.pdf all $OUT/same-all.pdf; }               # every box ticked, as the window comes
same_most() { clean $IN/before.pdf most $OUT/same-most.pdf 477; }        # without the box for hidden layers
# The file of this story. The form has to stay a form, because somebody has to fill it in
black() { clean $OUT/mistake.pdf black $OUT/black.pdf 455 477; }

wrong() { # what many people do: draw black boxes over what one sees, with the tool for shapes. The same file as the other programs get
  begin $IN/before.pdf; sheet 1; click 885 56; steady 5; click 1166 98; steady 5
  drag 930 530 1019 551; drag 796 617 884 638; steady 5
  sheet 2; drag 639 392 746 414; drag 776 652 938 700; steady 5
  sheet 3; drag 703 575 763 593; drag 1050 594 1093 611; drag 635 612 659 629; drag 897 764 1050 808; steady 5
  click 718 56; steady 5; shot wrong; as $OUT/wrong.pdf
}

# --- The form ---
form() {
  begin $OUT/black.pdf; sheet 4; click 940 326; say "Joint Oil No. 3"; steady 5; click 940 389; say "4"; click 940 451; say "Robot 12"; click 940 513; say "1 January 2027"
  click 647 587; click 647 622; click 647 656; steady 10; shot form; as $OUT/form.pdf
}

# --- The signature, with a certificate that we made ourselves ---
sign() {
  begin $OUT/form.pdf; sheet 4; click 168 777; steady 10; click 78 120; till "Digital Signature"
  click 1020 208; say $IN/robot-12.p12; click 1060 255; say one-drop; click 910 447; say "The secret is out"; click 1210 702; key ctrl+a; say 15
  click 807 865; steady 5; click 807 865; steady 5; click 807 865; steady 10; drag 460 770 618 694; steady 10; at 1230 790; steady 5; shot sign
  click 1240 860; made $OUT/form-signed.pdf; steady 20; mv $OUT/form-signed.pdf $OUT/signed.pdf
}

# --- Two versions of the order ---
compare() {
  begin $IN/order.pdf; key alt+shift+v; steady 15; click 861 544; till "Select PDF to compare"; click 680 676; key ctrl+a; say $IN/order-2.pdf; key Return; gone "Select PDF to compare"; steady 30; shot compare
  wheel 527 600 down 5; steady 10; shot compare-below
  key ctrl+shift+d; steady 10; key c; till "Structural comparison report"; shot compare-report   # a list of what changed, without looking at it
}

# --- The file that still has the secret in it gets a password ---
lock() {
  begin $OUT/mistake.pdf; key ctrl+shift+p; till "Protect Document"; click 620 428; say with-two-they-dance; click 620 479; say with-two-they-dance
  click 900 637; key ctrl+a; say $OUT/locked.pdf; shot lock; click 1142 702; made $OUT/locked.pdf
}

# --- The first job for the reader, with the two files that the page gives away ---
first() {
  begin $OUT/wrong.pdf; key ctrl+f; steady 10; say marmalade; key Return; steady 15; shot first-boxes   # the words under the boxes
}
