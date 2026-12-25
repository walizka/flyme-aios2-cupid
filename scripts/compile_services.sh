#!/usr/bin/env bash
# Kompiluje poprawiony services.jar na telefonie z dzialajacym Flyme (USB debugging), wynik trafia do prebuilt/.
# Potem: SKIP_EXTRACT=1 ./build.sh ...    Uzycie: scripts/compile_services.sh NUMER_SERYJNY
set -euo pipefail
cd "$(dirname "$0")/.."; S=${1:?numer seryjny z: adb devices}; D=/data/local/tmp/svc; mkdir -p prebuilt
adb -s "$S" shell "rm -rf $D; mkdir $D"; adb -s "$S" push work/fix/services.jar $D/services.jar
adb -s "$S" shell "cd $D && chmod 644 services.jar && /apex/com.android.art/bin/dex2oat64 --dex-file=$D/services.jar --dex-location=/system/framework/services.jar --oat-file=$D/services.odex --instruction-set=arm64 --compiler-filter=speed --class-loader-context='PCL[/system/framework/com.android.location.provider.jar]' --android-root=/system -j4 --runtime-arg -Xms64m --runtime-arg -Xmx512m"
for e in odex vdex; do adb -s "$S" pull $D/services.$e prebuilt/; done; adb -s "$S" shell "rm -rf $D"
