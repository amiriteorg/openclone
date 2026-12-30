# Runs once in the VM before the program is used.
M=/opt/material
mkdir -p ~/work/in/{textures,plants/textures,camp/textures,lantern/textures,robot,sounds} ~/work/out ~/godot
unzip -q /opt/programs/godot.zip -d ~/godot
tar xf /opt/robot.tar.xz -C ~/work/in/robot                       # ours. robot.py says how Blender saved it
cp $M/*.hdr $M/{rusty,leafy,grass_path,weathered,red_brick,mossy,bark}*.jpg ~/work/in/textures/
# A model's file looks for its shape next to it, and for its pictures in the folder "textures".
cp $M/{grass_medium,fern}*.{gltf,bin} ~/work/in/plants/; cp $M/{grass_medium,fern}*.jpg ~/work/in/plants/textures/
cp $M/stone_fire_pit*.{gltf,bin} ~/work/in/camp/; cp $M/stone_fire_pit*.jpg ~/work/in/camp/textures/
cp $M/Lantern*.{gltf,bin} ~/work/in/lantern/; cp $M/Lantern*.jpg ~/work/in/lantern/textures/
python3 /opt/sounds.py ~/work/in/sounds
