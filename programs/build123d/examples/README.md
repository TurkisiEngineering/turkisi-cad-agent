# build123d · örnekler

Durum: taslak (draft).

## Örnek listesi

| Dosya | Parça | Beklenen | Bu makinede ölçülen (8 Aralık 2026, build123d 0.13.0) |
|---|---|---|---|
| [block_with_hole.py](block_with_hole.py) | 40 x 30 x 10 mm blok, Ø8 boydan boya delik (duman testi parçası) | hacim 11497.3452 mm3, kutu 40 x 30 x 10 mm, 1 katı, geçerli | hacim 11497.3452 mm3, kutu 40.000 x 30.000 x 10.000 mm, `is_valid` True, 1 katı, 7 yüz, 15 kenar, alan 3950.7964 mm2 |

Çalıştırma (depo kökünde):

```
python programs/build123d/examples/block_with_hole.py
python skills/cad-build123d/scripts/measure.py out/block_with_hole.step --expect-volume 11497.35 --expect-bbox 40 30 10
```

Çıktı `out/` altına yazılır; bu klasör `.gitignore` içinde.

## Her örnekte olanlar

- Başta docstring: parça, çalıştırma komutu, beklenen ölçüler ve hesabı.
- Adlı parametre bloğu (mm).
- Betiğin kendisi beklenen hacmi hesaplar, ölçülen hacimle yan yana basar.
- STEP çıktısı `out/` altına; ölçüm `measure.py` ile STEP üzerinden.
- Bu tabloda beklenen ve ölçülen sayılar, ölçüm tarihi ve build123d sürümü.

Yeni örnek eklerken aynı düzeni kullan; ölçmediğin sayıyı tabloya yazma.
