#!/usr/bin/env bash
# KASUJE WSZYSTKIE DANE z Xiaomi 12. Telefon w fastboot, bootloader odblokowany.  ./flash.sh NUMER_SERYJNY
set -euo pipefail
cd "$(dirname "$0")"; S=${1:?numer seryjny z: fastboot devices}
f() { fastboot -s "$S" "$@"; }; v() { f getvar "$1" 2>&1 | sed -n "s/^$1: *//p" | tr -d '\r' | head -1; }
[ "$(v product)" = cupid ] || { echo "to nie jest Xiaomi 12 (cupid)"; exit 1; }
[ "$(v unlocked)" = yes ] || { echo "bootloader jest zablokowany"; exit 1; }
(cd out && sha256sum -c SHA256SUMS)
read -rp "To skasuje cały telefon $S. Wpisz TAK: " a; [ "$a" = TAK ] || exit 1
f set_active a
f flash vbmeta_a out/vbmeta.img; f flash vbmeta_system_a out/vbmeta_system.img
f flash boot_a out/boot.img; f flash vendor_boot_a out/vendor_boot.img; f flash dtbo_a out/dtbo.img
f -S 64M flash super out/super.img
f -w; f reboot
