# Runs once in the VM before the program is used.
M=/opt/material
mkdir -p ~/work/in/plants/textures ~/work/out ~/blender
tar xf /opt/programs/blender-5.3.1-linux-x64.tar.xz -C ~/blender --strip-components 1
cp $M/* ~/work/in/
# A plant's file looks for its shape next to it, and for its pictures in the folder "textures".
mv ~/work/in/*.gltf ~/work/in/*.bin ~/work/in/plants/
mv ~/work/in/{grass,fern,dandelion,shrub,fir}*.jpg ~/work/in/plants/textures/
