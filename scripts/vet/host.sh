#!/bin/bash
# Runs as root on a Linux machine with KVM. Strangers' code is only opened inside throwaway VMs:
# the first can download and holds nothing worth stealing, the second scans and has no network.
#   host.sh build        make the VM image once (needs genisoimage or xorriso)
#   host.sh fetch JOB    download the projects in jobs/JOB/list.tsv
#   host.sh scan JOB     scan what was downloaded
#   host.sh desk JOB N   start clean desktop N of what a job downloaded, without a network. It runs until it is closed.
#                        One more number gives it that many processors in place of 8
#   host.sh talk JOB N   pass one message to that desktop, and its answer back
#   host.sh close JOB N  end that desktop, or its place in the queue
#   host.sh clean JOB    delete what a job left behind
# A VM waits until there is room for it, so any number can be started.
# This machine never mounts a disk that a VM wrote.
set -euo pipefail

HOME_DIR=/opt/openclone-vet
STATE=/var/lib/private/openclone-vet
UEFI=/usr/share/OVMF
DEBIAN=https://cloud.debian.org/images/cloud/trixie/20261217-2695/debian-13-genericcloud-amd64-20261217-2695.qcow2
DEBIAN_SHA512=95353a3ba8480eb3560ccbb6cff82738d9d0fb066cc30fff9ce8d6978468f8cb82d5b935b8f150d3f481f33dba62be6b2236e7a79111e33569762269867a2e42
PRIVATE="0.0.0.0/8 10.0.0.0/8 100.64.0.0/10 127.0.0.0/8 169.254.0.0/16 172.16.0.0/12 192.168.0.0/16 224.0.0.0/4 240.0.0.0/4 ::/0"

LEAVE=40  # GB of memory that stay free for everything else on this machine
DESKS=$HOME_DIR/desks

[[ ${2-build} =~ ^[a-z0-9-]{1,60}$ ]] || { echo "Bad job name." >&2; exit 2; }

# Runs as an account that exists only while the VM does, and can touch its own folder and /dev/kvm. Whatever else runs here
# goes first: if memory runs out, which Linux allows while files still fill most of it, a VM is ended and nothing else.
vm() { # vm STAGE JOB MINUTES [N]
  local stage=$1 job=$2 minutes=$3 name=$1${4:+-$4} net cores; cores=$(cores "$stage")
  if [ "$stage" = scan ] || [ "$stage" = desk ]; then
    net=(-p PrivateNetwork=yes -p RestrictAddressFamilies=AF_UNIX)
  else
    # The internet only: not this machine, its containers, or a private network it belongs to.
    local card; card=$(ip -o route get 1.1.1.1 | sed -E 's/.* dev ([^ ]+).*/\1/')
    net=(-p "RestrictNetworkInterfaces=$card" -p "IPAddressDeny=$PRIVATE"
         -p "RestrictAddressFamilies=AF_UNIX AF_INET")
  fi
  # One at a time looks for room, and keeps its turn until its VM is there and counts. Whoever doesn't fit lets the next one look.
  exec 9> "$HOME_DIR/turn.lock"
  while :; do
    [ ! -e "$DESKS/$job.$name.stop" ] || exit 0
    if flock -n 9; then
      if room $(($(memory "$stage") + 4)) "$cores"; then break; fi
      flock -u 9
    fi
    sleep 2
  done
  systemd-run --quiet --wait --pipe --collect --unit="openclone-vet-$job-$name" \
    -p DynamicUser=yes -p User=openclone-vet -p SupplementaryGroups=kvm \
    -p StateDirectory="openclone-vet/$job" -p StateDirectoryMode=0700 -p UMask=0077 \
    -p DevicePolicy=closed -p "DeviceAllow=/dev/kvm rw" \
    -p ProtectSystem=strict -p ProtectHome=yes -p PrivateTmp=yes -p ProtectProc=invisible \
    -p TemporaryFileSystem=/opt:ro -p "BindReadOnlyPaths=$HOME_DIR" \
    -p "InaccessiblePaths=-/srv -/run/docker.sock -/run/containerd -/run/dbus -/run/tailscale -/var/lib/docker -/var/lib/incus -/etc/ssh" \
    -p NoNewPrivileges=yes -p CapabilityBoundingSet= -p RestrictNamespaces=yes -p RestrictSUIDSGID=yes \
    -p LockPersonality=yes -p ProtectKernelTunables=yes -p ProtectKernelModules=yes -p ProtectKernelLogs=yes \
    -p ProtectControlGroups=yes -p ProtectClock=yes -p ProtectHostname=yes -p SystemCallArchitectures=native \
    -p "MemoryMax=$(($(memory "$stage") + 4))G" -p MemorySwapMax=0 -p TasksMax=512 -p LimitCORE=0 -p LimitFSIZE=250G \
    -p "CPUQuota=${cores}00%" -p OOMScoreAdjust=1000 -p Nice=10 -p CPUWeight=20 -p IOWeight=20 -p "RuntimeMaxSec=${minutes}min" \
    "${net[@]}" /bin/bash "$HOME_DIR/host.sh" _inside "$job" "$stage" "$name" "$cores" 9>&- &
  until systemctl -q is-active "openclone-vet-$job-$name" || ! kill -0 $! 2>/dev/null; do sleep 0.2; done
  exec 9>&-
  [ ! -e "$DESKS/$job.$name.stop" ] || systemctl stop "openclone-vet-$job-$name" 2>/dev/null || true # it can be gone already
  wait $!
}

# One program at a desk used 4 to 11 GB. The scanners and the downloads get more.
memory() { if [ "$1" = desk ]; then echo 12; else echo 32; fi; }
cores() { local all want=16; all=$(nproc); [ "$1" != desk ] || want=$share; echo $((want < all ? want : all)); }

room() { # room GB PROCESSORS: is there as much left, after what the VMs that already run may still take?
  # Six desks on 32 processors once shared them, and a program that draws slowly lost clicks. So nothing is shared.
  local left group most taken busy=0 quota period
  left=$(awk '/^MemAvailable:/ { printf "%d", $2 * 1024 }' /proc/meminfo)
  for group in /sys/fs/cgroup/system.slice/openclone-vet-*.service; do
    most=$(cat "$group/memory.max" 2>/dev/null) || continue
    # Only "anon" is really taken. Files that it has read count as free above.
    taken=$(awk '$1 == "anon" { print $2 }' "$group/memory.stat" 2>/dev/null) || continue
    left=$((left - most + taken))
    read -r quota period < "$group/cpu.max" || continue
    busy=$((busy + quota / period))
  done
  [ $((busy + $2)) -le "$(nproc)" ] || return 1
  [ "$left" -ge $((($1 + LEAVE) << 30)) ]
}

inside() { # already confined by vm()
  local job=$1 stage=$2 name=$3 cores=$4 dir net base=$HOME_DIR/base.qcow2 disks=() talk=()
  dir=$STATE/$job; cd "$dir"
  rm -rf "tar-$name"; mkdir "tar-$name"; cp "$HOME_DIR"/{guest.sh,signals.py} "$HOME_DIR/jobs/$job"/* "tar-$name/"
  [ "$stage" != desk ] || base=$dir/root-fetch.qcow2
  echo "$stage" > "tar-$name/stage"; tar cf "job-$name.tar" -C "tar-$name" .; rm -r "tar-$name"
  disk() { disks+=(-drive "if=none,id=$1,$2" -device "virtio-blk-pci,drive=$1,serial=$1"); }
  rm -f "root-$name.qcow2" "out-$name.raw"
  if [ "$stage" = build ]; then
    qemu-img create -q -f qcow2 -F qcow2 -b "$HOME_DIR/debian.qcow2" "root-$name.qcow2" 30G
    disk root "file=root-$name.qcow2,format=qcow2"
    disk seed "file=$HOME_DIR/jobs/$job/seed.iso,format=raw,readonly=on"
  else
    qemu-img create -q -f qcow2 -F qcow2 -b "$base" "root-$name.qcow2" 120G
    disk root "file=root-$name.qcow2,format=qcow2"
  fi
  cp "$UEFI/OVMF_VARS_4M.fd" "vars-$name.fd"  # this image resets once under the old BIOS
  truncate -s 4G "out-$name.raw"
  disk job "file=job-$name.tar,format=raw,readonly=on"
  disk out "file=out-$name.raw,format=raw"
  if [ "$stage" = fetch ]; then
    rm -f src.qcow2; qemu-img create -q -f qcow2 src.qcow2 200G; disk src "file=src.qcow2,format=qcow2"
  fi
  [ "$stage" != scan ] || disk src "file=src.qcow2,format=qcow2,readonly=on"
  if [ "$stage" = desk ]; then # one line to the outside: a socket in this folder, for host.sh talk
    rm -f "$name.sock" "console-$name.log"
    talk=(-device virtio-serial-pci -chardev "socket,id=desk,path=$name.sock,server=on,wait=off"
          -device virtserialport,chardev=desk,name=desk)
  fi
  net=(-nic none)
  [ "$stage" = scan ] || [ "$stage" = desk ] || net=(-netdev user,id=n,ipv6=off -device virtio-net-pci,netdev=n,romfile=)
  exec qemu-system-x86_64 -name "openclone-vet-$job-$name" -nodefaults -no-user-config \
    -drive "if=pflash,format=raw,readonly=on,file=$UEFI/OVMF_CODE_4M.fd" \
    -drive "if=pflash,format=raw,file=vars-$name.fd" \
    -machine q35,accel=kvm -cpu host -smp "$cores" -m "$(memory "$stage")G" -display none -vga none -monitor none \
    -serial "file:console-$name.log" -no-reboot -device virtio-rng-pci "${disks[@]}" \
    "${net[@]}" "${talk[@]}" \
    -sandbox on,obsolete=deny,elevateprivileges=deny,spawn=deny,resourcecontrol=deny
}

finished() { # a VM writes its results in one go at the end, and they start with a file called ok
  [ "$(tar xOf "$STATE/$1/out-$2.raw" ./ok 2>/dev/null | head -c 20)" = "$2" ] ||
    { echo "The $2 VM did not finish. See $STATE/$1/console-$2.log" >&2; exit 1; }
}

seat=${3:-1} share=${4:-8}
[[ ${1:-} == _inside || $seat =~ ^[1-9][0-9]?$ ]] || { echo "Bad desk number." >&2; exit 2; }
[[ ${1:-} == _inside || $share =~ ^[1-9][0-9]?$ ]] || { echo "Bad number of processors." >&2; exit 2; }

case ${1:-} in
  build)
    cd "$HOME_DIR"; mkdir -p jobs/build
    [ -f debian.qcow2 ] || { curl -fsSL -o debian.part "$DEBIAN"; mv debian.part debian.qcow2; }
    echo "$DEBIAN_SHA512  debian.qcow2" | sha512sum -c --quiet
    printf '#cloud-config\nruncmd:\n - mkdir -p /run/job\n - tar xf /dev/disk/by-id/virtio-job -C /run/job\n - bash /run/job/guest.sh\n' > jobs/build/user-data
    echo 'instance-id: openclone-vet' > jobs/build/meta-data
    if command -v genisoimage >/dev/null; then iso=genisoimage; else iso="xorriso -as mkisofs"; fi
    (cd jobs/build; $iso -quiet -output seed.iso -volid cidata -joliet -rock user-data meta-data)
    vm build build 60
    finished build build
    qemu-img convert -O qcow2 "$STATE/build/root-build.qcow2" base.part && mv base.part base.qcow2
    tar xOf "$STATE/build/out-build.raw" ./versions.txt | head -c 4000 | tr -cd '[:print:]\n' | tee versions.txt
    rm -rf "$STATE/build" /var/lib/openclone-vet/build jobs/build ;;
  fetch)
    # The first VM tries these addresses and stops if one of them answers.
    ip -4 -o addr | awk '{ split($4, a, "/"); if (a[1] != "127.0.0.1") print a[1] }' > "$HOME_DIR/jobs/$2/near.txt"
    vm fetch "$2" 180; finished "$2" fetch ;;
  scan) vm scan "$2" 480; finished "$2" scan ;;
  desk)
    # A program's disk lies on top of the base disk. After a new "build" the two don't fit any more, and Linux starts all the same, half broken.
    [ ! "$HOME_DIR/base.qcow2" -nt "$STATE/$2/root-fetch.qcow2" ] ||
      { echo "This program's disk is missing, or older than the base disk. Do \"fetch\" again." >&2; exit 1; }
    mkdir -p "$DESKS"
    exec 8> "$DESKS/$2.desk-$seat.lock" # the desk keeps this lock for as long as it is there
    flock -n 8 || { echo "Desk $seat is open. Close it first." >&2; exit 1; }
    screen=$STATE/$2/console-desk-$seat.log log=$DESKS/$2.desk-$seat.log
    rm -f "$screen" "$DESKS/$2.desk-$seat.stop"
    # Whoever asked for it may be gone before it is ready. Then nobody would close it, so it ends here.
    trap 'touch "$DESKS/$2.desk-$seat.stop"; systemctl stop "openclone-vet-$2-desk-$seat" 2>/dev/null || true' EXIT
    trap 'exit 1' HUP INT TERM
    setsid nohup bash "$HOME_DIR/host.sh" _desk "$2" "$seat" "$share" > "$log" 2>&1 < /dev/null &
    exec 8>&-; trap '' PIPE
    waited=0
    until [ ! -L "$screen" ] && timeout 10 grep -qs 'desk is ready' "$screen"; do
      kill -0 $! 2>/dev/null || { echo "Desk $seat ended before it was ready." >&2; tail -n 5 "$log" >&2; exit 1; }
      [ ! -e "$screen" ] || waited=$((waited + 1))
      [ $waited -lt 900 ] || { echo "Desk $seat wasn't ready after 15 minutes, so it is closed. See $screen" >&2; exit 1; }
      sleep 1; echo . 2>/dev/null || exit 1 # nobody listens any more
    done
    trap - EXIT ;;
  _desk)
    trap 'rm -f "$STATE/$2/"{root,out,vars,job}-"desk-$seat".* "$STATE/$2/desk-$seat.sock"' EXIT
    vm desk "$2" 720 "$seat" ;;
  close)
    mkdir -p "$DESKS"
    for _ in $(seq 30); do
      touch "$DESKS/$2.desk-$seat.stop"
      systemctl stop "openclone-vet-$2-desk-$seat" 2>/dev/null || true
      flock -w 2 "$DESKS/$2.desk-$seat.lock" true && exit 0
    done
    echo "Desk $seat is still there." >&2; exit 1 ;;
  talk) # a length, a message, and the same back. Nothing here reads what is in it.
    [ ! -L "$STATE/$2/desk-$seat.sock" ] || exit 1
    exec flock "$DESKS/$2.desk-$seat.talk" python3 -I -c '
import socket, sys
message = sys.stdin.buffer.read()
if len(message) < 8 or len(message) != 8 + int.from_bytes(message[:8], "big"): sys.exit("The message was cut off.")
line = socket.socket(socket.AF_UNIX); line.connect(sys.argv[1])
def pull(count):
    data = b""
    while len(data) < count:
        part = line.recv(min(count - len(data), 1 << 20))
        if not part: sys.exit("The desktop is gone.")
        data += part
    return data
line.sendall(message)
size = pull(8); sys.stdout.buffer.write(size + pull(min(int.from_bytes(size, "big"), 1 << 28)))
' "$STATE/$2/desk-$seat.sock" ;;
  clean)
    for lock in "$DESKS/$2."*.lock; do
      [ ! -e "$lock" ] || flock -n "$lock" true || { echo "A desk is open. Close it first: $lock" >&2; exit 1; }
    done
    rm -rf "${STATE:?}/$2" "/var/lib/openclone-vet/$2" "${HOME_DIR:?}/jobs/$2" "${DESKS:?}/$2."* ;;
  _inside) inside "$2" "$3" "$4" "$5" ;;
  *) sed -n 2,14p "$0"; exit 2 ;;
esac
