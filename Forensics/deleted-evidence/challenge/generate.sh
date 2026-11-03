#!/usr/bin/env bash
#
# Generator for the forensics challenge "deleted-evidence".
#
# Builds a small partitioned NTFS disk image (a seized Windows drive) with a
# realistic user tree and ONE deleted file, recovery_code.txt, whose content is
# the gzip of the ROT13 of the flag. Players recover the deleted file with TSK /
# Autopsy / FTK Imager and decode it.
#
# REQUIRES: Linux + root (losetup/mount), plus: sleuthkit, ntfs-3g, util-linux.
#   sudo apt-get install -y sleuthkit ntfs-3g util-linux fdisk
#   sudo ./generate.sh
# Analysis of the produced image is cross-platform; only this build step is Linux.
set -euo pipefail

FLAG="InIt{d3l3t3d_but_n0t_g0n3}"          # change freely
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$HERE/dist"; mkdir -p "$OUT"
IMG="$OUT/evidence.img"
SIZE_MB=12
OFFB=$((2048*512))                          # partition starts at LBA 2048

rm -f "$IMG"
dd if=/dev/zero of="$IMG" bs=1M count=$SIZE_MB status=none
printf 'label: dos\nstart=2048, type=7\n' | sfdisk "$IMG" >/dev/null 2>&1

SZ=$(( SIZE_MB*1024*1024 - OFFB ))
LP=$(losetup -f --show -o $OFFB --sizelimit $SZ "$IMG")
cleanup() { mountpoint -q "$HERE/_mnt" && umount "$HERE/_mnt" || true; losetup -d "$LP" 2>/dev/null || true; rm -rf "$HERE/_mnt"; }
trap cleanup EXIT

mkntfs -F -Q -L RECOVERY "$LP" >/dev/null 2>&1
mkdir -p "$HERE/_mnt"; mount "$LP" "$HERE/_mnt"
M="$HERE/_mnt"

mkdir -p "$M/Users/j.morris/Documents" "$M/Users/j.morris/Desktop" "$M/Users/j.morris/Pictures" "$M/\$Recycle.Bin"
echo "Quarterly report draft - do not distribute."      > "$M/Users/j.morris/Documents/report_q3.txt"
echo "shopping: milk, bread, usb cable"                  > "$M/Users/j.morris/Desktop/todo.txt"
printf '\xff\xd8\xff\xe0JFIF decoy image data'           > "$M/Users/j.morris/Pictures/logo.jpg"
echo "bXktd2lmaS1wYXNzd29yZA=="                          > "$M/Users/j.morris/Documents/wifi_backup.txt"  # decoy base64
echo "desktop.ini settings"                              > "$M/Users/j.morris/Desktop/desktop.ini"

# the target: ROT13 of the flag, gzip-compressed so `strings` can't surface it,
# then deleted -- recoverable with icat, not overwritten.
printf '%s' "$FLAG" | tr 'A-Za-z' 'N-ZA-Mn-za-m' | gzip -n > "$M/Users/j.morris/Documents/recovery_code.gz"
sync
rm "$M/Users/j.morris/Documents/recovery_code.gz"
sync
umount "$M"; losetup -d "$LP"; trap - EXIT; rm -rf "$M"

echo "[+] wrote $IMG"
echo "[+] flag  = $FLAG"
