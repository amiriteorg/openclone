# The step "black" in PdfCraft 0.23.2. scripts/try/hand.sh has the commands used here. Points are places on the screen, 1600 by 1000.
IN=/home/person/work/in OUT=/home/person/work/out

begin() { # a PdfCraft that has never been used, with one file
  app ~/program/AppRun "$1"; steady 60; big; steady 30
  click 953 888; click 1184 103; click 1476 121; steady 5   # three notes that lie over the page: no graphics card, a form, a comment
}
as() { # as file.pdf: saves under a new name. The system has no window for it here, so PdfCraft shows its own. In an empty folder it always looks the same
  local empty; empty=$(mktemp -d); key ctrl+shift+s; steady 15; key ctrl+a; say "$empty"; key Return; steady 10
  click 772 536; key ctrl+a; say "$1"; steady 5; click 970 618; made "$empty/$1"; steady 20; mv "$empty/$1" "$OUT/$1"
}
black() {
  begin $IN/before.pdf; click 84 435; steady 10; click 105 255; steady 15   # Redact a PDF, Find text and redact
  say marmalade; key Return; steady 15; shot hits; click 853 727; steady 5   # Return marks them all
  click 1575 895; steady 5; click 1350 261; steady 15; shot found; click 115 195; steady 5; drag 758 772 912 816; steady 10   # sheet 3: the word in the picture of the label
  click 1350 231; steady 15; drag 634 656 800 704; steady 10; shot hand     # sheet 2: the handwriting
  click 245 973; steady 15; shot apply; click 976 553; steady 30; shot applied; sleep 12; click 1350 201; steady 15; shot letter; as bars.pdf
  click 101 315; steady 15; shot sanitize; click 968 561; steady 30; shot sanitized; as clean.pdf
}
