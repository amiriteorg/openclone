#!/bin/bash
# Runs as root on a Linux machine with KVM. Strangers' code is only opened inside throwaway VMs:
# the first can download and holds nothing worth stealing, the second scans and has no network.
#   host.sh build        make the VM image once (needs genisoimage or xorriso)
#   host.sh fetch JOB    download the projects in jobs/JOB/list.tsv
#   host.sh scan JOB     scan what was downloaded
#   host.sh desk JOB     start what a desktop job downloaded, without a network, until somebody ends it
#   host.sh ready JOB    wait until somebody sits at that desk, for at most 5 minutes
#   host.sh talk JOB     pass one message to that desktop, and its answer back
#   host.sh clean JOB    delete what a job left behind
# This machine never mounts a disk that a VM wrote.
set -euo pipefail

HOME_DIR=/opt/openclone-vet
STATE=/var/lib/private/openclone-vet
UEFI=/usr/share/OVMF
DEBIAN=https://cloud.debian.org/images/cloud/trixie/20261217-2695/debian-13-genericcloud-amd64-20261217-2695.qcow2
DEBIAN_SHA512=95353a3ba8480eb3560ccbb6cff82738d9d0fb066cc30fff9ce8d6978468f8cb82d5b935b8f150d3f481f33dba62be6b2236e7a79111e33569762269867a2e42
PRIVATE="0.0.0.0/8 10.0.0.0/8 100.64.0.0/10 127.0.0.0/8 169.254.0.0/16 172.16.0.0/12 192.168.0.0/16 224.0.0.0/4 240.0.0.0/4 ::/0"

[[ ${2:-build} =~ ^[a-z0-9-]{1,60}$ ]] || { echo "Bad job name." >&2; exit 2; }

# Runs as an account that exists only while the VM does, and can touch its own folder and /dev/kvm.
vm() { # vm STAGE JOB MINUTES
  local stage=$1 job=$2 minutes=$3 net
  if [ "$stage" = scan ] || [ "$stage" = desk ]; then
    net=(-p PrivateNetwork=yes -p RestrictAddressFamilies=AF_UNIX)
  else
    # The internet only: not this machine, its containers, or a private network it belongs to.
    local card; card=$(ip -o route get 1.1.1.1 | sed -E 's/.* dev ([^ ]+).*/\1/')
    net=(-p "RestrictNetworkInterfaces=$card" -p "IPAddressDeny=$PRIVATE"
         -p "RestrictAddressFamilies=AF_UNIX AF_INET")
  fi
  systemd-run --quiet --wait --pipe --collect --unit="openclone-vet-$job-$stage" \
    -p DynamicUser=yes -p User=openclone-vet -p SupplementaryGroups=kvm \
    -p StateDirectory="openclone-vet/$job" -p StateDirectoryMode=0700 -p UMask=0077 \
    -p DevicePolicy=closed -p "DeviceAllow=/dev/kvm rw" \
    -p ProtectSystem=strict -p ProtectHome=yes -p PrivateTmp=yes -p ProtectProc=invisible \
    -p TemporaryFileSystem=/opt:ro -p "BindReadOnlyPaths=$HOME_DIR" \
    -p "InaccessiblePaths=-/srv -/run/docker.sock -/run/containerd -/run/dbus -/run/tailscale -/var/lib/docker -/var/lib/incus -/etc/ssh" \
    -p NoNewPrivileges=yes -p CapabilityBoundingSet= -p RestrictNamespaces=yes -p RestrictSUIDSGID=yes \
    -p LockPersonality=yes -p ProtectKernelTunables=yes -p ProtectKernelModules=yes -p ProtectKernelLogs=yes \
    -p ProtectControlGroups=yes -p ProtectClock=yes -p ProtectHostname=yes -p SystemCallArchitectures=native \
    -p MemoryMax=36G -p MemorySwapMax=0 -p TasksMax=512 -p LimitCORE=0 -p LimitFSIZE=250G \
    -p Nice=10 -p CPUWeight=20 -p IOWeight=20 -p "RuntimeMaxSec=${minutes}min" \
    "${net[@]}" /bin/bash "$HOME_DIR/host.sh" _inside "$job" "$stage"
}

inside() { # already confined by vm()
  local job=$1 stage=$2 dir net base=$HOME_DIR/base.qcow2 disks=() talk=()
  dir=$STATE/$job; cd "$dir"
  mkdir -p "tar-$stage"; cp "$HOME_DIR"/{guest.sh,signals.py} "$HOME_DIR/jobs/$job"/* "tar-$stage/"
  [ "$stage" != desk ] || base=$dir/root-fetch.qcow2
  echo "$stage" > "tar-$stage/stage"; tar cf "job-$stage.tar" -C "tar-$stage" .; rm -r "tar-$stage"
  disk() { disks+=(-drive "if=none,id=$1,$2" -device "virtio-blk-pci,drive=$1,serial=$1"); }
  rm -f "root-$stage.qcow2" "out-$stage.raw"
  if [ "$stage" = build ]; then
    qemu-img create -q -f qcow2 -F qcow2 -b "$HOME_DIR/debian.qcow2" "root-$stage.qcow2" 30G
    disk root "file=root-$stage.qcow2,format=qcow2"
    disk seed "file=$HOME_DIR/jobs/$job/seed.iso,format=raw,readonly=on"
  else
    qemu-img create -q -f qcow2 -F qcow2 -b "$base" "root-$stage.qcow2" 120G
    disk root "file=root-$stage.qcow2,format=qcow2"
  fi
  cp "$UEFI/OVMF_VARS_4M.fd" "vars-$stage.fd"  # this image resets once under the old BIOS
  truncate -s 4G "out-$stage.raw"
  disk job "file=job-$stage.tar,format=raw,readonly=on"
  disk out "file=out-$stage.raw,format=raw"
  if [ "$stage" = fetch ]; then
    rm -f src.qcow2; qemu-img create -q -f qcow2 src.qcow2 200G; disk src "file=src.qcow2,format=qcow2"
  fi
  [ "$stage" != scan ] || disk src "file=src.qcow2,format=qcow2,readonly=on"
  if [ "$stage" = desk ]; then # one line to the outside: a socket in this folder, for host.sh talk
    rm -f desk.sock console-desk.log
    talk=(-device virtio-serial-pci -chardev socket,id=desk,path=desk.sock,server=on,wait=off
          -device virtserialport,chardev=desk,name=desk)
  fi
  net=(-nic none)
  [ "$stage" = scan ] || [ "$stage" = desk ] || net=(-netdev user,id=n,ipv6=off -device virtio-net-pci,netdev=n,romfile=)
  exec qemu-system-x86_64 -name "openclone-vet-$job-$stage" -nodefaults -no-user-config \
    -drive "if=pflash,format=raw,readonly=on,file=$UEFI/OVMF_CODE_4M.fd" \
    -drive "if=pflash,format=raw,file=vars-$stage.fd" \
    -machine q35,accel=kvm -cpu host -smp 16 -m 32G -display none -vga none -monitor none \
    -serial "file:console-$stage.log" -no-reboot -device virtio-rng-pci "${disks[@]}" \
    "${net[@]}" "${talk[@]}" \
    -sandbox on,obsolete=deny,elevateprivileges=deny,spawn=deny,resourcecontrol=deny
}

finished() { # a VM writes its results in one go at the end, and they start with a file called ok
  [ "$(tar xOf "$STATE/$1/out-$2.raw" ./ok 2>/dev/null | head -c 20)" = "$2" ] ||
    { echo "The $2 VM did not finish. See $STATE/$1/console-$2.log" >&2; exit 1; }
}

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
  desk) vm desk "$2" 720 ;;
  ready) timeout 300 sh -c "until grep -qs 'desk is ready' '$STATE/$2/console-desk.log'; do sleep 1; done" ;;
  talk) # a length, a message, and the same back. Nothing here reads what is in it.
    exec flock "$HOME_DIR/jobs/$2/talk.lock" python3 -I -c '
import socket, sys
line = socket.socket(socket.AF_UNIX); line.connect(sys.argv[1])
def pull(count):
    data = b""
    while len(data) < count:
        part = line.recv(min(count - len(data), 1 << 20))
        if not part: sys.exit("The desktop is gone.")
        data += part
    return data
line.sendall(sys.stdin.buffer.read())
size = pull(8); sys.stdout.buffer.write(size + pull(min(int.from_bytes(size, "big"), 1 << 28)))
' "$STATE/$2/desk.sock" ;;
  clean) rm -rf "${STATE:?}/$2" "/var/lib/openclone-vet/$2" "${HOME_DIR:?}/jobs/$2" ;;
  _inside) inside "$2" "$3" ;;
  *) sed -n 2,12p "$0"; exit 2 ;;
esac
