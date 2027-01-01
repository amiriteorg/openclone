# The step "black" in Open PDF Studio 2026.52.8. scripts/try/hand.sh has the commands used here. Points are places on the screen, 1600 by 1000.
# While a mark waits, its edge moves. So the screen never stands still, and these steps wait by the clock.
IN=/home/person/work/in OUT=/home/person/work/out

begin() { # an Open PDF Studio that has never been used, with one file
  app ~/program/AppRun "$1"; steady 60; big; steady 30; click 1583 167; steady 10   # no, it shouldn't open every PDF from now on
}
name() { sleep 8; key ctrl+a; say "$OUT/$1"; key Return; made "$OUT/$1"; sleep 8; } # fills in the window that asks for a file
hit() { click 700 $((248 + 16 * $1)); sleep 10; }                                   # hit 3: the results on sheet 3
black() {
  begin $IN/before.pdf; click 318 44; steady 10; key ctrl+f; steady 10; say marmalade; key Return; steady 15; shot hits   # it finds, but it can't black out what it found
  hit 3; shot found; click 698 90; sleep 3                                        # Redact: each place by hand
  drag 601 455 664 470; sleep 2; drag 752 607 802 620; sleep 2                    # behind the label, and in the layer that nobody sees: the search shows both
  drag 494 631 550 645; sleep 2; drag 827 648 862 662; sleep 2; drag 430 665 454 679; sleep 2; drag 679 811 819 843; sleep 4; shot label
  hit 2; drag 436 458 534 482; sleep 2; drag 566 703 713 746; sleep 4; shot hand
  hit 1; drag 709 589 790 607; sleep 2; drag 582 671 663 689; sleep 4; shot letter
  local sheet; for sheet in 1 2 3; do                                             # Apply works on one sheet only, so three times
    hit $sheet; click 743 90; sleep 8; shot "apply-$sheet"; click 959 590; sleep 15; click 622 565; sleep 4
  done
  click 1052 202; sleep 3; shot applied; key ctrl+shift+s; name bars.pdf
  key ctrl+d; sleep 8; wheel 800 600 down 30; sleep 4; click 620 409; sleep 10; shot hidden   # Document Properties, Inspect hidden information
  click 597 433; click 597 448; click 597 463; click 597 478; sleep 3; click 665 616; name clean.pdf; shot cleaned
  click 979 715; sleep 3; key ctrl+o; sleep 8; say $OUT/clean.pdf; key Return; sleep 15
  click 16 231; sleep 6; click 124 301; sleep 6; click 137 224; sleep 5; shot bookmark; key ctrl+shift+s; name more.pdf       # the bookmark with the word in it goes, by hand
  click 28 44; sleep 5; click 112 617; sleep 5; shot export; click 620 624; sleep 8; shot flat; click 878 566; name flat.pdf   # Flattened Copy for Sharing
}
