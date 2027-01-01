# The step "black" in Stirling PDF 3.6.3. scripts/try/hand.sh has the commands used here. Points are places on the screen, 1600 by 1000.
IN=/home/person/work/in OUT=/home/person/work/out

begin() { # a Stirling PDF that has never been used, with one file. It asks for an account, and works without one
  app ~/program/AppRun "$1"; steady 90; big; steady 30
  click 1046 685; steady 10; click 799 839; steady 20; click 276 842; steady 5; click 1249 926; steady 5   # Next, Continue without signing in, two notes
}
as() { click 1072 38; steady 5; click 895 77; steady 15; key ctrl+a; say "$OUT/$1"; key Return; made "$OUT/$1"; steady 10; } # as file.pdf: saves a copy
tool() { click 1570 85; steady 10; click "$1" "$2"; steady 15; } # from one tool to another, in the list on the right
sheet() { # sheet 3: shows that sheet, always in the same size. Once it opened the file in 60 percent instead of 95, and our bars missed the words
  click 1046 968; key ctrl+a; say 95; key Return; steady 10; click 563 969; key ctrl+a; say "$1"; key Return; steady 10
}
black() {
  begin $IN/before.pdf; click 1371 317; steady 15; click 1256 150; steady 5      # Redact. A note about the form comes back after each change
  click 1405 602; steady 3; say marmalade; click 1538 603; steady 5; shot word
  click 1451 713; steady 5; wheel 1450 850 down 10; steady 5; shot more; click 1451 980; steady 40; shot hits
  click 1451 191; steady 5; click 1517 282; steady 10; click 1256 150; steady 5  # the same tool, by hand
  sheet 3; drag 821 726 964 767; steady 10; shot label       # the word in the picture of the label
  sheet 2; drag 708 618 858 664; steady 10; shot hand        # the handwriting
  click 1455 504; steady 10; click 965 588; steady 40; shot applied; as bars.pdf
  tool 1376 608; shot sanitize; click 1339 305; click 1339 333; click 1339 361; steady 3; click 1451 452; steady 30; as sanitized.pdf   # Sanitize, with three boxes that it leaves empty by itself
  click 1570 85; steady 10; wheel 1450 800 down 15; steady 5; wheel 1450 800 up 5; steady 8; click 1416 559; steady 15; click 1451 239; steady 30; shot remarks   # Remove Annotations
  click 1570 85; steady 10; wheel 1450 700 up 30; steady 8; click 1420 928; steady 15; click 1205 817; steady 10; click 918 567; steady 10       # Edit Table of Contents: the line with the word goes
  wheel 800 700 down 30; steady 10; click 1132 905; steady 30; shot contents
  tool 1371 637; click 1339 249; steady 5; click 1452 312; steady 30; as clean.pdf   # Flatten: the fields become part of the page
}
