# The step "black" in PdfCraft's test version of 31 December 2026: the same as pdfcraft.sh does in the finished version 0.23.2. Some buttons
# are in other places. scripts/try/hand.sh has the commands used here. Points are places on the screen, 1600 by 1000.
IN=/home/person/work/in OUT=/home/person/work/out

begin() { # a PdfCraft that has never been used, with one file
  app ~/program/AppRun "$1"; steady 60; big; steady 30
  click 953 888; click 1184 103; click 1526 121; steady 5   # three notes that lie over the page: no graphics card, a form, a comment
}
as() { # as file.pdf: saves under a new name. The system has no window for it here, so PdfCraft shows its own. In an empty folder it always looks the same
  local empty; empty=$(mktemp -d); key ctrl+shift+s; steady 15; key ctrl+a; say "$empty"; key Return; steady 10
  click 772 536; key ctrl+a; say "$1"; steady 5; click 970 618; made "$empty/$1"; steady 20; mv "$empty/$1" "$OUT/$1"
}
sheet() { twice 1575 611; key ctrl+a; say "$1"; key Return; steady 15; } # sheet 3: shows that sheet
black() {
  begin $IN/before.pdf; click 84 495; steady 10; click 105 273; steady 15   # Redact a PDF, Find text and redact
  say marmalade; key Return; steady 15; shot hits; click 858 741; steady 5  # Return marks them all
  key ctrl+0; steady 10; sheet 3; shot found; click 115 201; steady 5; drag 931 799 1085 834; steady 10; shot label   # the word in the picture of the label
  sheet 2; click 115 201; steady 5; drag 803 678 968 727; steady 10; shot hand     # the handwriting
  click 111 973; steady 15; shot apply; click 976 557; steady 40; shot applied; sleep 12; sheet 1; shot letter; as bars.pdf
  click 101 345; steady 15; shot sanitize; click 971 565; steady 40; shot sanitized; as clean.pdf
}
