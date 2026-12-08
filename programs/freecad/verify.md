# FreeCAD · doğrulama

> Durum: taslak (draft). Kaynak: FreeCAD wiki ve kaynak kodu, freecad-mcp `docs/tools.md`, `docs/execution.md`.
> Bu makinede denenmedi.

Amaç: FreeCAD modelinde ölçüm yapmanın ve sonucu raporlamanın yolunu tarif etmek.

## Ölçüm araçları

| Ne | Nasıl | Kaynak |
|---|---|---|
| Nesne özellikleri (boy, yerleşim) | MCP `get_object`, `get_objects` | freecad-mcp `docs/tools.md` |
| Hacim | `obj.Shape.Volume` | [TopoShape API](https://wiki.freecad.org/TopoShape_API) |
| Alan | `obj.Shape.Area` | [Part TopoShape](https://wiki.freecad.org/Part_TopoShape) |
| Sınır kutusu | `obj.Shape.BoundBox`; `XMin`, `XMax`, `XLength`, `YLength`, `ZLength`, `Center` | [Part TopoShape](https://wiki.freecad.org/Part_TopoShape), FreeCAD kaynak `src/Base/BoundBox.pyi` |
| Kütle merkezi | `obj.Shape.CenterOfMass` | [Part TopoShape](https://wiki.freecad.org/Part_TopoShape) |
| Katı sayısı | `len(obj.Shape.Solids)` | [TopoShape API](https://wiki.freecad.org/TopoShape_API) |
| Geçerlilik | `obj.Shape.isValid()`; daha ayrıntılı `obj.Shape.check()` | [TopoShape API](https://wiki.freecad.org/TopoShape_API) |
| Arayüzde ölçü | **Tools → Measure** (Std Measure, 1.0 ile geldi) | [Std Measure](https://wiki.freecad.org/Std_Measure) |
| Kütle özellikleri | 26.3 ile yeni **Mass Properties** komutu (hacim, kütle, yoğunluk, alan, ağırlık merkezi, atalet) | [FreeCAD 26.3 sürüm notu](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3); Python karşılığı bilinmiyor |

Ajan bu değerleri `execute_code` ile okur, `include_screenshot: false` ile (kaynak: `docs/tools.md`, screenshot
seçenekleri). Hazır betik: `skills/cad-freecad/scripts/measure_shape.py`; ayrıntı:
`skills/cad-freecad/references/freecad-python-measuring.md`.

## Zorunlu kontroller

Her modelleme adımından sonra ve "bitti" demeden önce:

1. `get_objects`: beklenen nesneler var, beklenmeyen yok.
2. Son nesne için `isValid()` `True`, `len(Solids)` beklenen sayı (çoğu parçada 1).
3. Hacim: şartnamedeki elle hesapla karşılaştır. Kesme sonrası hacim değişmediyse kesme ıskaladı.
4. Sınır kutusu: üç boy şartnameyle aynı.
5. Delik ve cep konumları: kesici nesnenin `Placement` değerini `get_object` ile geri oku.
6. Betik sonucu `completed` geometriyi onaylamaz (kaynak: `docs/execution.md`); 1 ile 5 her zaman yapılır.

Hub geneli ilke: `shared/measure-before-claim.md`, skill: `cad-verify`.

## Rapor biçimi

Her ölçüm bir satır: büyüklük, beklenen, ölçülen, fark, sonuç. Ölçülmeyen satır "ölçülmedi" yazar, boş kalmaz.

```text
Parça: SmokeTest/Plate
| Büyüklük      | Beklenen          | Ölçülen           | Fark  | Sonuç  |
| hacim (mm³)   | 11497.345         | ...               | ...   | GEÇTİ  |
| kutu (mm)     | 40 x 30 x 10      | ...               | ...   | GEÇTİ  |
| katı sayısı   | 1                 | ...               |       | GEÇTİ  |
| isValid       | True              | ...               |       | GEÇTİ  |
```

Ortak çıktı biçimi: `shared/output-format.md`.
