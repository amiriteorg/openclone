#!/bin/bash
# Part of guest.sh, for a job that uses programs instead of reading their code. Runs as root inside a throwaway VM.
#   fetch   has the internet. It installs a plain desktop from Debian and downloads the programs, but runs none of them.
#   desk    has no network card. It shows a desktop, and does what desk.py asks until it is told to stop.
# shellcheck disable=SC2154  # J, O and the functions used here come from guest.sh

fetch() {
  online; alone
  set -eE; trap 'stop "line $LINENO failed"' ERR
  export DEBIAN_FRONTEND=noninteractive
  apt-get -q update
  # The small cloud kernel has no pen or mouse of its own making, so this uses Debian's normal one.
  apt-get -qy install --no-install-recommends linux-image-amd64 xserver-xorg-core xserver-xorg-video-dummy \
    xserver-xorg-input-libinput x11-xserver-utils x11-utils xinput xdotool openbox dbus dbus-x11 at-spi2-core imagemagick \
    mesa-vulkan-drivers libgl1-mesa-dri libegl1 libgles2 vulkan-tools fonts-dejavu fonts-open-sans fonts-liberation2 \
    colord-data libimage-exiftool-perl squashfs-tools python3-venv python3-evdev python3-numpy python3-pil python3-opencv libxcb-cursor0 \
    libxkbcommon-x11-0 libxdamage1 wmctrl libasound2t64 libpulse0 libfuse2t64 xclip procps zstd unzip
  mapfile -t extra < <(grep -E '^[a-z0-9][a-z0-9.+-]*$' $J/packages.txt || true)
  [ ${#extra[@]} = 0 ] || apt-get -qy install --no-install-recommends "${extra[@]}"
  rm -f /boot/*-cloud-*; update-grub 2>/dev/null
  python3 -m venv --system-site-packages /opt/check; /opt/check/bin/pip -q install psd-tools==1.10.9
  useradd --create-home --shell /bin/bash person
  mkdir -p /opt/programs /opt/material
  local file; for file in $J/material-*; do [ ! -f "$file" ] || cp "$file" "/opt/material/${file##*/material-}"; done
  while IFS=$'\t' read -r name sha url; do
    echo "downloading $name"
    if [ ${#sha} = 40 ]; then # a repository at one commit, which git checks itself
      git init -q "/opt/programs/$name"; git -C "/opt/programs/$name" fetch -q --depth 1 "$url" "$sha"
      git -C "/opt/programs/$name" checkout -q "$sha"; continue
    fi
    if [[ $url = docker://* ]]; then # a server in a container image, which skopeo checks itself. "packages" has to name skopeo and podman
      skopeo copy -q --retry-times 8 "$url@sha256:$sha" "oci-archive:/opt/programs/$name"; continue
    fi
    curl -fsSL -A test-material/1.0 --retry 8 --retry-all-errors --connect-timeout 15 -o "/opt/programs/$name" "$url"
    echo "$sha  /opt/programs/$name" | sha256sum -c --quiet
  done < $J/downloads.tsv
  trap - ERR; set +eE
  finish
}

desk() {
  [ "$(ls /sys/class/net)" = lo ] || stop "this VM has a network card"
  modprobe uinput || stop "no pen"
  sysctl -qw net.ipv4.ip_unprivileged_port_start=80 # servers want port 80, and here they run as the person at the desk
  # Some servers don't start without a network card, because they want its number. This one leads nowhere.
  { modprobe dummy && ip link add nowhere type dummy && ip addr add 192.0.2.1/32 dev nowhere && ip link set nowhere up; } || stop "no card that leads nowhere"
  local own; own=/run/user/$(id -u person)
  mkdir -p /run/desk "$own"; chown person "$own" /run/desk; chmod 700 "$own"
  python3 -I $J/pen.py & sleep 1
  cat > /etc/X11/xorg.conf <<'X'
Section "Device"
  Identifier "card"
  Driver "dummy"
  VideoRam 256000
EndSection
Section "Monitor"
  Identifier "screen"
  HorizSync 5-1000
  VertRefresh 5-200
  Modeline "1600x1000" 132.25 1600 1696 1864 2128 1000 1003 1009 1038
EndSection
Section "Screen"
  Identifier "all"
  Device "card"
  Monitor "screen"
  DefaultDepth 24
  SubSection "Display"
    Depth 24
    Modes "1600x1000"
  EndSubSection
EndSection
X
  Xorg :0 -nolisten tcp -noreset vt1 > /run/desk/xorg.log 2>&1 &
  export DISPLAY=:0
  for _ in $(seq 60); do xdpyinfo >/dev/null 2>&1 && break; sleep 1; done
  xhost +SI:localuser:person >/dev/null; xset s off
  # The screen makes room for a pen when one comes near for the first time. A program that runs by then can take the first stroke for a mouse.
  { [ -p /run/desk/pen ] && timeout 10 bash -c 'echo "800 500" > /run/desk/pen'; } || echo "the pen doesn't work"
  mkdir -p /home/person/{work,bin}; chmod -R a+rX /opt/programs /opt/material
  local own_file; for own_file in $J/*.sh $J/*.py $J/*.xz; do [ ! -f "$own_file" ] || install -m 644 "$own_file" /opt/; done
  chown -R person: /home/person
  runuser -u person -- env HOME=/home/person XDG_RUNTIME_DIR="$own" dbus-run-session -- bash -c \
    'echo "$DBUS_SESSION_BUS_ADDRESS" > /run/desk/bus; exec openbox' > /run/desk/openbox.log 2>&1 &
  # Unpacked and built here and not in the other VM, because this runs code from the program.
  local app; for app in /opt/programs/*.AppImage; do
    [ -f "$app" ] || continue
    (cd /home/person; cp "$app" app; chmod a+rx app; runuser -u person -- ./app --appimage-extract >/dev/null; rm app)
  done
  for app in /opt/programs/*/; do
    [ -d "$app/.git" ] || continue
    cp -r "$app" /home/person/program; chown -R person: /home/person/program
    (cd /home/person/program; runuser -u person -- env HOME=/home/person bash -e /opt/build.sh > /run/desk/build.log 2>&1) || echo "the build failed"
  done
  runuser -u person -- env HOME=/home/person bash -e /opt/prepare.sh || echo "prepare.sh failed"
  python3 -I $J/ears.py
  finish
}
