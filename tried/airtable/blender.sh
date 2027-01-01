# The 24 robots of the shop, each with its own fault, drawn by Blender without its window. See robots.py.
# The robot itself is tried/unity/robot.tar.xz, and robot.sh of that test says where it comes from. Put it at ~/work/robot.glb first.
[ -d ~/blender ] || { mkdir ~/blender; tar xf /opt/programs/blender-*.tar.xz -C ~/blender --strip-components 1; }

draw() { # draw, or draw bolt null …
  mkdir -p ~/work/out/robots
  ~/blender/blender --background --python-exit-code 1 --python /opt/robots.py -- ~/work/robot.glb ~/work/out/robots "$@" > ~/work/out/robots.log 2>&1 || { tail -n 20 ~/work/out/robots.log; exit 1; }
}
