# DESIGN_SPEC · block-with-hole (test girdisi)

Bu dosya `verify_table.py` testinin girdisidir; gerçek bir parça şartnamesi değildir.

## Amaç

40 x 30 x 10 mm blok, ortasında Z yönünde boydan boya Ø8 delik. Orijin bloğun merkezinde
(build123d `Box` ve `Cylinder` varsayılanı).

## D tablosu

| id | özellik | nominal | tolerans | birim | nasıl ölçülür |
|---|---|---|---|---|---|
| D1 | uzunluk (X) | 40.00 | ±0.10 | mm | sınır kutusu xsize |
| D2 | genişlik (Y) | 30.00 | ±0.10 | mm | sınır kutusu ysize |
| D3 | kalınlık (Z) | 10.00 | ±0.10 | mm | sınır kutusu zsize |
| D4 | delik çapı | 8.00 | ±0.05 | mm | silindir yüzü çapı |

## V tablosu (elle hesap)

```
blok   40 × 30 × 10      = 12000.000 mm³
delik  π × 4² × 10       =   502.655 mm³
hacim  12000 - 502.655   = 11497.345 mm³  (nominal 11497.3 olarak yazıldı)
X aralığı  -40/2 .. 40/2 = -20..20 mm
```

| id | büyüklük | nominal | tolerans | birim | nasıl ölçülür |
|---|---|---|---|---|---|
| V0 | katı sayısı | 1 | 0 | adet | katı sorgusu |
| V1 | hacim | 11497.3 | ±1.0 | mm³ | hacim aracı |
| V2 | X aralığı | -20..20 | ±0.10 | mm | sınır kutusu xmin, xmax |
