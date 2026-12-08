# FreeCAD · örnekler

> Durum: taslak (draft). Burada henüz **doğrulanmış** örnek yok: FreeCAD bu makinede kurulu değildi.

Amaç: FreeCAD için doğrulanmış örnek parçaları listelemek.

## Örnek listesi

| Örnek | Durum | Tarif |
|---|---|---|
| 40 x 30 x 10 mm blok, Ø8 boydan boya delik | aday, denenmedi | [smoke-test.md](../smoke-test.md) adım 5; beklenen hacim 11497.345 mm³ |

Kaynak repodaki örnekler (bizde denenmedi): freecad-mcp `docs/examples.md` (flanş, oyuncak araba, 2B çizimden
modelleme) ve `examples/cantilever_fem.py` (FEM, `docs/tools.md` bundan söz eder).
Bağlantı: [github.com/neka-nat/freecad-mcp](https://github.com/neka-nat/freecad-mcp).

Açık: duman testi yayında geçince ilk satır "doğrulandı" olur ve ölçülen değerler buraya yazılır.

## Her örnekte olanlar

Bir örnek ancak şunlarla "doğrulandı" sayılır:

1. İstem ya da araç çağrıları (ajanın gerçekten gönderdiği).
2. Beklenen değerler ve hesabı.
3. Ölçülen değerler (`Volume`, `BoundBox`, `Solids`, `isValid()`), tarih, FreeCAD ve freecad-mcp sürümü.
4. İsteğe bağlı: `get_view` ile alınmış bir görüntü ve dışa aktarılmış STEP.
