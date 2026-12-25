#!/usr/bin/env bash
# Sklada port Flyme 12.7 (AIOS 2) z Meizu 20 na Xiaomi 12 (cupid) z oficjalnych paczek, ktore pobierasz sam.
# ./build.sh meizu20_update.zip cupid_hyperos_ota.zip
set -euo pipefail
cd "$(dirname "$0")"; MZ=$(realpath "${1:?paczka Meizu 20}"); XM=$(realpath "${2:?paczka HyperOS cupid}")
for c in python3 erofsfuse mkfs.erofs fsck.erofs lpmake llvm-objdump llvm-objcopy llvm-readelf clang zstd avbtool; do command -v $c >/dev/null || { echo "brak: $c"; exit 1; }; done
[ "$(md5sum < "$MZ" | cut -c1-32)" = 6538511fa699e6e7eb6cf6eb9fb74fee ] || { echo "inna paczka Meizu niz 12.7.0.0A"; exit 1; }
[ "$(md5sum < "$XM" | cut -c1-32)" = f0c58ba08f9f1c182789f60632b84339 ] || { echo "inna paczka HyperOS niz OS3.0.4.0.VLCMIXM"; exit 1; }
W=work; mkdir -p $W/{meizu,xiaomi,m_sys,m_ven,x_ven,x_odm,fix,empty} out
clean() { for m in m_sys m_ven x_ven x_odm; do fusermount3 -u $W/$m 2>/dev/null || true; done; }; trap clean EXIT; clean
[ -n "${SKIP_EXTRACT:-}" ] || {
  python3 -I scripts/extract_payload.py "$MZ" $W/meizu system,system_ext,product,vendor | tee $W/meizu.txt
  python3 -I scripts/extract_payload.py "$XM" $W/xiaomi vendor,odm,vendor_dlkm,boot,vendor_boot,dtbo | tee $W/xiaomi.txt
  ! grep -q ZLA $W/meizu.txt $W/xiaomi.txt; }
erofsfuse $W/meizu/system.img $W/m_sys; erofsfuse $W/meizu/vendor.img $W/m_ven; erofsfuse $W/xiaomi/vendor.img $W/x_ven; erofsfuse $W/xiaomi/odm.img $W/x_odm
O=vendor/overlay/FrameworksResTarget_Vendor.apk
python3 -I scripts/patch_brightness_overlay.py $W/x_ven/overlay/FrameworksResTarget_Vendor.apk $W/fix/overlay.apk
python3 -I scripts/patch_fingerprint_hal.py $W/x_ven/bin/hw/mfp-daemon $W/fix/mfp-daemon $W/fix
python3 -I scripts/patch_services.py $W/m_sys/system/framework/services.jar $W/fix/services.jar
python3 -I - $W <<'PY'
import json,sys,os
W=sys.argv[1]; J=lambda n,d: json.dump(d,open(f'{W}/{n}.json','w'))
F='system/framework/'; A=F+'oat/arm64/services.'; rep={F+'services.jar':f'{W}/fix/services.jar'}; rem=[A+'art']
if os.path.exists('prebuilt/services.odex') and os.path.exists('prebuilt/services.vdex'): rep.update({A+'odex':'prebuilt/services.odex',A+'vdex':'prebuilt/services.vdex'})
else: rem+=[A+'odex',A+'vdex']; print('uwaga: brak prebuilt/services.odex, pierwszy start i system beda wolniejsze (scripts/compile_services.sh)')
if os.path.exists(f'{W}/m_sys/{F}services.jar.prof'): rem.append(F+'services.jar.prof')
J('system',{'replace':rep,'remove':rem})
J('vendor',{'replace':{'overlay/FrameworksResTarget_Vendor.apk':f'{W}/fix/overlay.apk','bin/hw/mfp-daemon':f'{W}/fix/mfp-daemon'}})
V=f'{W}/m_ven/'; S='vendor.meizu.sensor_aux@1.0-default-service'; f='vendor_file'; c='vendor_configs_file'
J('odm',{'dirs':[['etc/init',c],['etc/vintf/manifest',c],['bin/hw',f],['lib64/meizu',f]],
 'add':[['bin/hw/'+S,V+'bin/hw/'+S,'hal_sensors_default_exec','755'],['etc/init/sensor_aux.rc','odm/sensor_aux.rc',c,'644'],['etc/selinux/odm_sepolicy.cil','odm/odm_sepolicy.cil','sepolicy_file','644'],
 ['etc/vintf/manifest/vendor.meizu.sensor_aux.xml',V+f'etc/vintf/manifest/{S}.xml',c,'644']]+[['lib64/meizu/'+l,V+'lib64/'+l,f,'644'] for l in ('vendor.meizu.sensor_aux_m2381@1.0-default-impl.so','vendor.meizu.sensor_aux@1.0.so','libsnsapi.so','libsnsutils.so')]})
PY
pack() { python3 -I scripts/repack.py $W/$2 $W/$1.tar $W/$1.json; rm -f $W/$1_a.img; mkfs.erofs -zlz4hc,9 -b4096 -T1230768000 --tar=f $W/$1_a.img $W/$1.tar >$W/$1.log 2>&1 || { tail $W/$1.log; return 1; }; rm $W/$1.tar; fsck.erofs $W/$1_a.img | tail -1; }
pack odm x_odm; pack vendor x_ven & p=$!; pack system m_sys; wait $p
rm -f $W/mi_ext_a.img; mkfs.erofs -T1230768000 $W/mi_ext_a.img $W/empty >/dev/null 2>&1
P=(); s=0; for x in system_a:$W/system_a.img system_ext_a:$W/meizu/system_ext.img product_a:$W/meizu/product.img vendor_a:$W/vendor_a.img odm_a:$W/odm_a.img vendor_dlkm_a:$W/xiaomi/vendor_dlkm.img mi_ext_a:$W/mi_ext_a.img; do
  n=${x%%:*}; f=${x#*:}; b=$(stat -c %s $f); s=$((s+b)); P+=(--partition $n:readonly:$b:qti_dynamic_partitions_a --image $n=$f); done
echo "partycje: $((s/1000000)) MB z 9122 MB"
lpmake --metadata-size 65536 --super-name super --metadata-slots 3 --device super:9126805504 --group qti_dynamic_partitions_a:9122611200 --group qti_dynamic_partitions_b:9122611200 "${P[@]}" --sparse --output out/super.img 2>$W/super.log || { tail $W/super.log; exit 1; }
cp $W/xiaomi/{boot,vendor_boot,dtbo}.img out/
for v in vbmeta vbmeta_system; do avbtool make_vbmeta_image --flags 3 --padding_size 4096 --output out/$v.img; done
(cd out && sha256sum *.img > SHA256SUMS); echo GOTOWE; ls -l out
