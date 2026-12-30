# Runs once in the VM before the programs are used. It makes the raw clips, the voice with its slips and its noise, and the grey ramp.
# What is in ~/work/truth is only for check.py. Nobody opens it at the desk.
M=/opt/material
mkdir -p ~/work/in ~/work/out/shots ~/work/truth ~/tmp
python3 /opt/clips.py $M ~/work/in ~/work/truth
cp $M/aria.mp3 ~/work/in/music.mp3
if [ -f /opt/programs/kdenlive-26.12.0-x86_64.AppImage ]; then
  python3 -m venv ~/piper
  ~/piper/bin/pip -q install --no-index --find-links /opt/programs piper-tts onnx
  ~/piper/bin/python /opt/voice.py /opt/programs/en_US-ljspeech-high.onnx ~/work/in ~/work/truth | tee ~/work/truth/voice.txt
  cp /opt/programs/audacity-4.0.2.appimage ~/tmp/audacity; chmod u+x ~/tmp/audacity
  mkdir -p ~/audacity; (cd ~/audacity; ~/tmp/audacity --appimage-extract > /dev/null); rm ~/tmp/audacity
  # What a click on "Install" for speech recognition would download. There is no network here, so pip finds the same packages in a folder.
  mkdir -p ~/.config/pip ~/.cache/whisper
  printf '[global]\nno-index = true\nfind-links = /opt/programs\n' > ~/.config/pip/pip.conf
  cp /opt/programs/{large-v3-turbo,base}.pt ~/.cache/whisper/
fi
# A person's computer has a sound card. This one swallows the sound.
printf 'pcm.!default pulse\nctl.!default pulse\n' > ~/.asoundrc
