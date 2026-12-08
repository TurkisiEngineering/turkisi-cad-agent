# cad-freecad · FreeCAD Python ile ölçüm

> Durum: taslak (draft). Parçacıklar FreeCAD belgelerinden alındı ya da yalnız oradaki API adlarıyla yazıldı.
> Bu makinede FreeCAD olmadığı için hiçbiri çalıştırılmadı.

Kaynaklar (wiki.freecad.org bu makineden bot korumasına takıldı; içerik GitHub aynası
`FreeCAD/FreeCAD-documentation` ve FreeCAD kaynak kodu `main` dalından okundu):

- [Part TopoShape](https://wiki.freecad.org/Part_TopoShape): `Shape.Area`, `BoundBox`, `CenterOfMass`, `check()`, `exportStep()`
- [TopoShape API](https://wiki.freecad.org/TopoShape_API): `Volume`, `Solids`, `isValid()`, `check()`
- [Topological data scripting](https://wiki.freecad.org/Topological_data_scripting): `Part.makeBox`, `Part.makeCylinder`, `cut`, dışa aktarma
- [Part Box](https://wiki.freecad.org/Part_Box), [Part Cylinder](https://wiki.freecad.org/Part_Cylinder): `addObject`, özellikler
- FreeCAD kaynak: `src/Base/BoundBox.pyi` (`XMin`, `XMax`, `XLength`, `YLength`, `ZLength`, `Center`, `DiagonalLength`),
  `src/Mod/Part/App/TopoShape.pyi` (`Volume`, `Area`, `Solids`, `isValid`, `check`, `exportStep`),
  `src/App/Document.pyi` (`getObject`, `recompute`, `saveAs`)

## Bir nesneyi ölç

`execute_code` ile, `include_screenshot: false`:

```python
doc = App.getDocument("SmokeTest")
s = doc.getObject("Plate").Shape
bb = s.BoundBox
print("valid", s.isValid())
print("solids", len(s.Solids))
print("volume_mm3", round(s.Volume, 3))
print("area_mm2", round(s.Area, 3))
print("bbox_mm", round(bb.XLength, 3), round(bb.YLength, 3), round(bb.ZLength, 3))
print("bbox_min", round(bb.XMin, 3), round(bb.YMin, 3), round(bb.ZMin, 3))
print("com", s.CenterOfMass)
```

`App` adı `execute_code` ad alanında hazırdır (kaynak: freecad-mcp `docs/execution.md`). `YMin` ve `ZMin`,
`BoundBox.pyi` içinde `XMin` ile aynı biçimde tanımlıdır. Daha uzun ve JSON çıktılı sürüm:
`skills/cad-freecad/scripts/measure_shape.py`.

## Bir nesne kur ve ölç (Python yoluyla)

Wiki'deki Part Box örneğinin biçimi:

```python
import FreeCAD as App
doc = App.activeDocument()
box = doc.addObject("Part::Box", "myBox")
box.Length = 4
box.Width = 8
box.Height = 12
box.Placement = App.Placement(App.Vector(1, 2, 3), App.Rotation(75, 60, 30))
doc.recompute()
```

`recompute()` olmadan `Shape` güncellenmez; ölçmeden önce çağır (kaynak: örnekteki sıra).

Şekil düzeyinde (belgeye nesne eklemeden) hesap:

```python
import Part
box = Part.makeBox(40, 30, 10)
hole = Part.makeCylinder(4, 12, App.Vector(20, 15, -1), App.Vector(0, 0, 1))
plate = box.cut(hole)
print(round(plate.Volume, 3))   # beklenen 11497.345 (hesap, ölçülmedi)
```

`makeBox(length, width, height, [pnt, dir])` ve `makeCylinder(radius, height, [pnt, dir, angle])` imzaları
Topological data scripting sayfasından.

## Geçerlilik

- `isValid()`: şekil boş, null ya da bozuk değil mi (boolean).
- `check()`: yapıdaki hataları raporlar; `isValid()`'den ayrıntılı. Kaynak koda göre isteğe bağlı
  `runBopCheck` argümanı alır (`True` ise BOPCheck analizi de yapılır) ve `bool` döndüğü yazılı. Hata
  durumunda istisna atıp atmadığı belgede açık değil: `try/except` içinde çağır.

## Birimli değerler

```python
pq = FreeCAD.Units.parseQuantity
pq('10 mm')
```

Kaynak: [Units](https://wiki.freecad.org/Units). Düz sayılar mm sayılır.

## Dışa aktarma

```python
s = App.getDocument("SmokeTest").getObject("Plate").Shape
s.exportStep("C:/temp/plate.step")
s.exportStl("C:/temp/plate.stl")
```

`exportStep`, `exportStl`, `exportBrep`, `exportIges` bütün şekillerde var (kaynak: Topological data scripting).
Yol, FreeCAD'in çalıştığı makinede olmalı. `C:/temp` bir örnektir; klasör yoksa hata verir, kullanıcıya sor.
Tekrar okuma:

```python
import Part
r = Part.Shape()
r.read("C:/temp/plate.step")
print(round(r.Volume, 3))
```

Dışa aktarılan dosyayı tekrar okuyup hacmi karşılaştırmak, aktarmanın şekli bozmadığını gösterir.

## Arayüzde ölçüm (insan için)

- **Tools → Measure** (Std Measure, 1.0 ile geldi): uzaklık, açı, uzunluk, konum, alan, yarıçap, kütle merkezi.
  Kaynak: [Std Measure](https://wiki.freecad.org/Std_Measure).
- FreeCAD 26.3: yeni **Mass Properties** komutu (kaynak: GitHub release 26.3). Python karşılığı bilinmiyor.

Açık: 26.3'te bu API'lerin değişip değişmediği sürüm notlarından görülemedi (tam not wiki'de, açılmadı).
Yayında FreeCAD sürümü not edilip yukarıdaki betik bir kez çalıştırılacak ve buraya "denendi" yazılacak.
