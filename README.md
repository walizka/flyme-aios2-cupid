# Flyme 12.7 (AIOS 2) na Xiaomi 12 (cupid)

Nieoficjalny port systemu z Meizu 20 (Android 16) na bazie sprzętowej HyperOS 3.
Repo zawiera tylko skrypty i poprawki. Paczek Meizu i Xiaomi tu nie ma, pobierasz je sam.

**Wgranie kasuje cały telefon. Robisz to na własną odpowiedzialność.**

## Stan

Tabela dotyczy wersji testowej. Obraz z tego skryptu nie był jeszcze uruchomiony na telefonie.

| Funkcja | Stan |
|---|---|
| Start, ekran, dotyk | działa |
| Odcisk palca pod ekranem | działa według testu użytkownika |
| AOD z animacją | działa |
| Automatyczna jasność | nie działa poprawnie, trzymaj wyłączoną |
| Sieć komórkowa | nie działała w testach (SIM wykryty, brak zasięgu) |
| Aparat | wykrywa 7 kamer, zdjęcia nietestowane |
| Dźwięk, Bluetooth, rozmowy | nietestowane |

## Czego potrzebujesz

- Xiaomi 12 (`cupid`) z odblokowanym bootloaderem i kopią danych
- Linux, około 60 GB miejsca
- `python3 erofsfuse erofs-utils lpmake avbtool llvm clang zstd android-tools`
- pełna paczka Flyme 12.7.0.0A dla Meizu 20, MD5 `6538511fa699e6e7eb6cf6eb9fb74fee`
- pełna paczka OTA HyperOS `OS3.0.4.0.VLCMIXM` dla cupid, MD5 `f0c58ba08f9f1c182789f60632b84339`

## Budowanie i wgranie

```bash
./build.sh meizu20_update.zip cupid_ota.zip
./flash.sh NUMER_SERYJNY
```

Skrypt sprawdza sumy obu paczek i przerywa przy innej wersji.

Opcjonalnie, gdy masz już działający Flyme z debugowaniem USB, `scripts/compile_services.sh NUMER_SERYJNY`
skompiluje poprawiony `services.jar`. Zbuduj potem obraz ponownie z `SKIP_EXTRACT=1`, system będzie szybszy.

## Co zmieniają poprawki

- `patch_services.py`: Flyme obsługuje czytnik starszego typu tylko na wybranych modelach Meizu. Zdejmuje to ograniczenie, ustawia czytnik optyczny i jego położenie na ekranie.
- `patch_fingerprint_hal.py`: sterownik Xiaomi czeka na sygnały, które wysyła tylko MIUI. Po poprawce sam włącza i wyłącza tryb skanowania.
- `patch_brightness_overlay.py`: zakres jasności panelu Xiaomi 12.
- `odm/`: moduł czujników Meizu, bez którego system się restartuje, i jego uprawnienia SELinux.

Weryfikacja vbmeta jest wyłączona. SELinux działa w trybie enforcing.

## Powrót

Wgraj oficjalny fastboot ROM HyperOS dla cupid.
