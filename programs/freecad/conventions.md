# FreeCAD · kurallar ve gelenekler

> Durum: taslak (draft). Kaynak: FreeCAD wiki (GitHub aynası `FreeCAD/FreeCAD-documentation`, çünkü
> wiki.freecad.org bu makineden bot korumasına takıldı), FreeCAD kaynak kodu ve freecad-mcp `docs/tools.md`.
> Bu makinede denenmedi.

Amaç: FreeCAD ile çalışırken birim, eksen, adlandırma ve parametre geleneklerini sabitlemek.

## Birimler

- Uzunluk: mm. Birimsiz bir sayı mm sayılır. Kaynak: [Units](https://wiki.freecad.org/Units) sayfasındaki örnek,
  `Part.makeBox(pq('2in'), pq('2m')/100, 10)` için "50.8mm x 20mm x 10mm box" der: düz `10` = 10 mm.
- Birimli değer gerekirse `FreeCAD.Units.parseQuantity('10 mm')` (kaynak: aynı sayfa).
- Hacim mm³, alan mm² döner (uzunluk mm olduğundan). Rapor biçimi: `shared/units-and-axes.md`.
- Açı: MCP üzerinden yerleşim dönüşleri **derece** (protokol 2; kaynak: `docs/tools.md`, "Property and error
  contracts"). Placement açısı derece girilir, içeride radyan saklanır (kaynak: [Placement](https://wiki.freecad.org/Placement)).
- Kuvvet tuzağı: `create_object` / `edit_object` birimsiz kuvveti reddeder; `execute_code` içinde
  `Force = 1000` **1 N** demektir (kaynak: `docs/tools.md`, FEM bölümü). FEM'de her zaman `"1000 N"` gibi birimli yaz.

## Eksenler ve düzlemler

- Part Box: alt yüz XY düzleminde, ön sol köşe orijinde; `Length` X, `Width` Y, `Height` Z yönünde
  (kaynak: [Part Box](https://wiki.freecad.org/Part_Box)).
- Part Cylinder: alt yüz XY düzleminde, merkezi orijinde; eksen Z (kaynak: [Part Cylinder](https://wiki.freecad.org/Part_Cylinder)).
- `Part.makeBox` ve `Part.makeCylinder` için varsayılan yön `Vector(0, 0, 1)` (kaynak:
  [Topological data scripting](https://wiki.freecad.org/Topological_data_scripting)).
- Yerleşim: `Placement.Base` konum, `Rotation` dönüş. `App.Rotation(y, p, r)` sırasıyla Z, Y, X etrafında derece
  (kaynak: [Placement](https://wiki.freecad.org/Placement)). MCP'de yapı:
  `{"Base": {"x":..,"y":..,"z":..}, "Rotation": {"Axis": {"x":..,"y":..,"z":..}, "Angle": ..}}`
  (kaynak: `server.py` içindeki `create_object` örneği).

## Adlandırma

- Her nesneye anlamlı bir ad ver (ör. `Block`, `Hole`, `Plate`). Kaynak: freecad-mcp `asset_creation_strategy`
  istemi, madde 3.
- Nesne bağlantıları iç adla yapılır, alt öğeler `[nesne_adı, [alt_öğe, ...]]` biçiminde (kaynak: `docs/tools.md`).
- Draft fabrikaları (`Draft::Circle` vb.) adı kendileri verir; istenen ad `Label` olur. Sonraki çağrılarda
  **dönen adı** kullan (kaynak: `server.py`, `create_object` açıklaması).
- Kısıtlı modda ad: harf, rakam, alt çizgi; harf ya da alt çizgiyle başlar; en çok 100 karakter
  (kaynak: `docs/restricted-mode.md`). Her modda bu kurala uymak güvenlidir.
- Hub geneli: `shared/naming.md`.

## Parametreler

- Ana boylar önce sayı olarak yazılır (şartname: `design-spec` skill'i), sonra nesne özelliklerine girer.
- Bir boyu değiştirmek için nesneyi silip yeniden kurma: `edit_object` ile özelliği değiştir, `get_object` ile
  geri oku (kaynak: `asset_creation_strategy`, madde 4 ve 5).
- İfadeler (expressions) FreeCAD'de var ([Expressions](https://wiki.freecad.org/Expressions)); MCP'nin tipli
  araçlarıyla ifade yazmanın yolu belgede anlatılmıyor. Açık: yayında `execute_code` ile denenecek.

## Dışa aktarma

- Arayüzde: **File → Export...** (Ctrl+E) (kaynak: [Std Export](https://wiki.freecad.org/Std_Export)).
- Python'da her şeklin `exportStep()`, `exportStl()`, `exportBrep()`, `exportIges()` metodu var (kaynak:
  [Topological data scripting](https://wiki.freecad.org/Topological_data_scripting), "Loading and saving").
- MCP üzerinden: `execute_code` ile `obj.Shape.exportStep("<mutlak yol>.step")`. Dosya FreeCAD'in çalıştığı makineye
  yazılır. Büyük STEP için `timeout` parametresi (en çok 1800 s; kaynak: `docs/execution.md`).
- Programlar arası aktarım: `step-exchange` skill'i.
