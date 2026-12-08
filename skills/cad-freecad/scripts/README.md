# cad-freecad · scripts

> Durum: taslak (draft). İki betik de FreeCAD'siz bir makinede yazıldı; `measure_shape.py` hiç çalıştırılmadı,
> `rpc_check.py` için yalnız "bağlanamadı" yolu denendi.

Amaç: Bu skill'in çalıştırdığı yardımcı betikleri tutmak (yalnız standart kütüphane ya da programın kendi ortamı).

## Betik listesi

| Betik | Nerede çalışır | Ne yapar | Dayanak |
|---|---|---|---|
| `measure_shape.py` | FreeCAD içinde, `execute_code` ile | verilen nesnelerin hacmi, alanı, sınır kutusu, katı sayısı, geçerliliği, kütle merkezi; isteğe bağlı beklenen değerlerle karşılaştırma; nesne başına bir JSON satırı. Belgeyi değiştirmez | FreeCAD wiki Part TopoShape, TopoShape API; kaynak `TopoShape.pyi`, `BoundBox.pyi` |
| `rpc_check.py` | FreeCAD dışında, herhangi bir Python 3 | XML-RPC `ping()` ve `get_rpc_status()`; çıkış kodu 0 ya da 1 | freecad-mcp `docs/installation.md`, "Verify the connection on Windows" |

## Nasıl çalıştırılır

`measure_shape.py`: dosyanın başındaki `DOC`, `OBJECTS` ve `EXPECTED` değerlerini düzenle, bütün dosyayı
freecad-mcp `execute_code` aracına `code` olarak gönder (`include_screenshot: false`). Çıktıdaki `all_pass`
alanı tek başına yetmez: her satırı rapora yaz.

`rpc_check.py`: depo kökünde

```text
python skills/cad-freecad/scripts/rpc_check.py
python skills/cad-freecad/scripts/rpc_check.py --host 127.0.0.1 --port 9875
```

Tolerans değerleri (`0.01 mm³`, `0.001 mm`) bizim seçimimizdir, kaynakta sayı yok.
