# Not one of the ten jobs: what the article gives a beginner to do, words that slide in over a film. Exactly by its
# sentences, from the first screen of a Blender that nobody has used before. The film is ~/Videos/clip.mp4: 8 seconds
# of the one in blog/premiere.md. Use it after blender.sh of tried/maya, which has the hand movements.
pull() { # pull 364 787 745: from there to the right, with the button held
  at "$1" "$2"; still; xdotool mousedown 1; sleep 0.2
  local i; for i in {1..10}; do xdotool mousemove $(($1 + ($3 - $1) * i / 10)) "$2"; sleep 0.1; done
  xdotool mouseup 1; still
}
line() { click "$1" 593; still; }                     # the blue line, on the strip with the seconds
picture() { steady 8; import -window root ~/work/out/shots/"$1".png; }

first() {
  mkdir -p ~/work/out/shots; rm -rf ~/.config/blender
  app ~/blender/blender --gpu-backend opengl --window-geometry 0 0 1600 1000; sleep 6; big; steady 20
  click 800 708; still; click 641 656; steady 8                                            # Continue, Video Editing
  # The film: Add, Movie…, the folder, the film, Add Movie Strip. Then to the left, to the blue line
  click 358 568; still; click 393 658; still; steady 8; twice 388 187; steady 8; click 400 147; still; click 1088 649; still
  at 700 690; at 295 690; still; click 295 690; still; picture film
  # The words: Add, Text, click. The Home key shows all, and the right end makes it longer
  click 358 568; still; click 384 745; still; click 384 745; still; at 700 850; key Home; still; pull 364 787 745
  line 480; click 1339 185; still; twice 1440 200; still; key ctrl+a; say "Good night, Europe"; at 850 740; still; put 1500 327 130; picture words
  # The movement: where it ends first, and then where it begins
  line 375; click 1572 766; still; line 266; put 1500 766 -2000; click 1572 766; still; picture begin
  line 335; picture moving
  # Save: how many pictures, where to, Render Animation
  put 1287 539 195; click 1339 121; still; click 1572 524; still; steady 8; click 172 283; still; steady 8; picture folder
  click 1089 669; still; click 119 32; still; click 160 78; sleep 1; picture saving
}
