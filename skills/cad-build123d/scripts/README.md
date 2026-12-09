# cad-build123d · scripts

Durum: taslak (draft).

Bu skill'in çalıştırdığı yardımcı betikler. Yalnız Python standart kütüphanesi ve build123d kullanır.

## Betik listesi

| Betik | Ne yapar |
|---|---|
| `measure.py` | Bir STEP dosyasını build123d ile ölçer: katı sayısı, `is_valid`, hacim (mm3), alan (mm2), sınır kutusu (min, max, boyut), yüz ve kenar sayısı. İsteğe bağlı beklenen hacim ve kutu ile karşılaştırır; tutmazsa çıkış kodu 1. Çıktı JSON. |
| `mcp_smoke.py` | build123d-mcp sunucusunu stdio ile başlatır (yalnız standart kütüphane), el sıkışır, araçları listeler, `execute` ile 40 x 30 x 10 blok + Ø8 delik kurar, `measure` ve `validate` ile ölçüp elle hesapla karşılaştırır; son satır PASS ya da FAIL, çıkış kodu 0 ya da 1. Dosya yazmaz. |

## Nasıl çalıştırılır

Gerekenler: Python 3.11 ile 3.14 arası ve build123d (`pip install build123d`). Depo kökünde:

```
python skills/cad-build123d/scripts/measure.py out/block_with_hole.step
python skills/cad-build123d/scripts/measure.py out/block_with_hole.step --expect-volume 11497.35 --expect-bbox 40 30 10 --tol 0.01
```

`--tol` göreli toleranstır (varsayılan 0.01, yani %1). Kontroller: tek katı, geçerli, (verilirse) hacim, (verilirse) kutu.

8 Aralık 2026'da bu makinede (Windows 11, Python 3.13.13, build123d 0.13.0) denendi:
`out/block_with_hole.step` için `"volume_mm3": 11497.3452`, `"bbox_size": [40.0, 30.0, 10.0]`, `"solids": 1`,
`"valid": true`, `"pass": true`, çıkış kodu 0. `--expect-volume 12000` ile `"pass": false`, çıkış kodu 1.

MCP oturumunun içinde bu betik çalışmaz (sandbox `open` ve dosya erişimini engeller); orada `measure` ve `validate`
araçlarını kullan. Betik, dışa aktarılmış STEP'i MCP'den bağımsız olarak ikinci kez ölçmek içindir.
