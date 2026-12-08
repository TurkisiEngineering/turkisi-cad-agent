---
name: cad-freecad
description: Modelling procedure for FreeCAD through the freecad-mcp server (FreeCADMCP addon with an RPC server inside FreeCAD, MCP server via uvx). Covers the tool names, the measure-first working loop, typed tools versus execute_code, restricted mode and units. Use when the user mentions FreeCAD or asks to model, edit, measure or export a part in FreeCAD (FreeCAD ile parça, FreeCAD modeli, FreeCAD'de ölç).
status: draft
---

# cad-freecad

> Durum: taslak (draft). Bu hub'da yazıldı, çünkü kaynak repoda (neka-nat/freecad-mcp) skill yok.
> Dayanak: freecad-mcp `docs/tools.md`, `docs/execution.md`, `docs/configuration.md`, `docs/restricted-mode.md`,
> `src/freecad_mcp/server.py` ve FreeCAD wiki. Bu makinede denenmedi; ilk gerçek koşudan sonra düzeltilecek.

Amaç: FreeCAD'de MCP üzerinden bir parçayı küçük adımlarla kurmak ve her adımı ölçerek doğrulamak.

## Ne zaman kullanılır

- Kullanıcı FreeCAD dedi ya da açıkça FreeCAD modeli istiyor.
- `programs/freecad/mcp.json` içinde `"status": "active"`. Değilse kullanıcıya MCP'nin henüz `stub` olduğunu söyle,
  kurulum için `programs/freecad/install-windows.md` ve `programs/freecad/smoke-test.md` dosyalarını göster.
- Başka program adı geçiyorsa bu skill'i yükleme (AGENTS.md kural 1).

## Girdi

- Program kartı: `programs/freecad/PROGRAM.md` (birim `mm`, bağlantı yolu, sınırlar).
- Birincil kaynak: `programs/freecad/PROGRAM.md` içindeki "Birincil kaynaklar" tablosu.
- Şartname: ana boylar, delikler, malzeme. Yoksa önce `design-spec` skill'i.
- Gerekirse bilgi kartı: `knowledge/INDEX.md`.

## Bağlantı nasıl çalışır

1. FreeCAD açık. İçinde `FreeCADMCP` eklentisi yüklü; **MCP Addon** tezgâhında **Start RPC Server** basılmış.
   XML-RPC sunucusu varsayılan olarak `127.0.0.1:9875` dinler.
2. Ajan aracı MCP sunucusunu `uvx freecad-mcp` ile başlatır (stdio). MCP sunucusu ilk RPC gerektiren araç
   çağrısında eklentiye bağlanır.
3. Eklenti ile paket ayrı güncellenir; sürümler uyuşmazsa ilk araç cevabı bir uyarıyla başlar, `get_rpc_status`
   içinde `version_check` görünür.

Kaynak: freecad-mcp `README.md`, `docs/installation.md`, `docs/tools.md`.

## Araçlar

Gerçek adlar (kaynak: `docs/tools.md`, `server.py`). Parametreler: `skills/cad-freecad/references/tool-reference.md`.

| Araç | Ne için |
|---|---|
| `get_rpc_status` | bağlantı ve GUI sağlığı, eklenti sürümü; GUI iş parçacığını kullanmaz. İlk çağrı bu |
| `create_document` | yeni belge (`name`) |
| `list_documents` | açık belgeler |
| `reload_document` | kaydedilmiş belgeyi kapatıp açar (ör. headless betikten sonra) |
| `create_object` | nesne kurar: `doc_name`, `obj_type`, `obj_name`, `obj_properties` |
| `edit_object` | nesne özelliklerini değiştirir |
| `delete_object` | nesneyi siler |
| `get_objects` | belgedeki bütün nesneler |
| `get_object` | tek nesnenin özellikleri |
| `get_view` | ekran görüntüsü (`view_name`, `width`, `height`, `focus_object`) |
| `execute_code` | FreeCAD'in GUI iş parçacığında Python; `timeout`, `rollback` seçenekleri |
| `execute_code_async` | uzun hesap arka planda, `job_id` döner; belgeye `commit()` ile yazılır |
| `get_async_status` | arka plan işinin durumu ve hata izi |
| `execute_code_headless` | betik ayrı `freecadcmd` sürecinde; çökme GUI'yi etkilemez |
| `get_task_status` | zaman aşımına uğramış bir GUI işinin sonucu (`task_id`) |
| `get_parts_list`, `insert_part_from_library` | FreeCAD parça kütüphanesi |
| `run_fem_analysis` | var olan bir FEM analizinde CalculiX çalıştırır |

## Adımlar: çalışma döngüsü

1. **Önce sayılar.** Şartnameden ana boyları, delik çaplarını ve konumlarını yaz. Beklenen hacmi ve sınır kutusunu
   elle hesapla ve göster. Örnek: 40 x 30 x 10 blok, Ø8 boydan boya delik: 12000 - 160π = 11497.345 mm³.
2. **Durumu oku.** `get_rpc_status`, sonra `list_documents` ve `get_objects` (kaynak repodaki
   `asset_creation_strategy` istemi de işe `get_objects` ile başlamayı söyler). Var olan bir modeli bozma.
3. **Küçük adımlarla kur.** Her çağrıda bir nesne. Anlamlı ad ver (`Block`, `Hole`, `Plate`).
   Ara adımlarda `include_screenshot: false`.
4. **Geri oku.** Her kurma ya da düzenlemeden sonra `get_object` ile özelliklerin gerçekten uygulandığını gör
   (kaynak: `asset_creation_strategy`, madde 5). Draft nesnelerinde dönen adı kullan.
5. **Ölç.** `execute_code` ile `Shape.Volume`, `Shape.BoundBox`, `len(Shape.Solids)`, `Shape.isValid()` yazdır.
   Hazır betik: `skills/cad-freecad/scripts/measure_shape.py` (içeriğini `execute_code` ile gönder).
6. **Karşılaştır.** Ölçüleni beklenenle satır satır karşılaştır (`programs/freecad/verify.md` rapor biçimi).
7. **Düzelt.** Fark varsa sebebi bul, `edit_object` ile ilgili özelliği değiştir, 4 ile 6'yı tekrarla.
   Nesneyi silip baştan kurmak son çare. En çok 3 tur, sonra kullanıcıya durumu raporla.
8. **Son görüntü.** Bittiğinde bir kez `get_view` (ör. `Isometric`).

## Tipli araç mı, execute_code mu

- **Tipli araçlar** (`create_object`, `edit_object`, `get_object`): primitifler (`Part::Box`, `Part::Cylinder`,
  `Part::Cone`, `Part::Sphere`, `Part::Torus`), boolean (`Part::Cut` için `Base` ve `Tool` adla), `Part::Tube`,
  FEM nesneleri. Her adım ayrı kayıt, hata olursa nesne geri alınır (kaynak: `docs/tools.md`, hata sözleşmesi).
- **execute_code**: ölçüm, dışa aktarma, eskiz ve PartDesign gibi tipli aracın kurmadığı işler, Python tabanlı
  türler (`Draft::Point` gibi; kaynak: `server.py`). Değişen belgeyi korumak için `rollback=True` kullan.
- **execute_code_async**: GUI'ye dokunmayan uzun geometri hesabı; sonucu `commit(fn)` ile belgeye yaz.
- **execute_code_headless**: çökebilecek ağır OCCT işi (helis + `makePipeShell`, loft, sweep, çok B-spline boolean).
  Betik kendi modüllerini içe aktarır, belgeyi kendisi açar ve kaydeder; sonra `reload_document`.

Kaynak: `docs/execution.md`.

## Zaman aşımı ve durum

- `execute_code` varsayılan bütçesi 90 s; `timeout` en çok 1800 s. Zaman aşımında görev **sürer**:
  cevapta `task_id` ve `mutation_outcome: still_running` gelir. `get_task_status(task_id)` ile bekle, tekrar gönderme.
- Aynı anda tek betik: üst üste gelen çağrı `SCRIPT_BUSY` döner, sonra yeniden dene.
- `GUI_DISPATCH_STUCK` görürsen `get_rpc_status` ile bak; düzelmezse kullanıcıdan FreeCAD'i yeniden başlatmasını iste.
- `mutation_outcome` değerleri: `not_started`, `still_running`, `rolled_back`, `retained_invalid`,
  `cleanup_incomplete`, `partial_or_unknown`, `completed`. `completed` geometriyi onaylamaz.

Kaynak: `docs/execution.md`.

## Token tasarrufu: yalnız metin

- MCP sunucusu `--only-text-feedback` ile başlarsa isteğe bağlı ekran görüntüleri kapanır (kaynak: `docs/configuration.md`).
- Çağrı başına `include_screenshot: false`; görüntü gerekince `get_view` (o bayrakla da çalışır).
- `view_name`: `Isometric`, `Front`, `Top`, `Right`, `Back`, `Left`, `Bottom`, `Dimetric`, `Trimetric`.

## Güvenlik ve kısıtlı mod

- `execute_code` FreeCAD içinde her Python kodunu kullanıcının yetkisiyle çalıştırır. RPC sunucusunu yalnız
  localhost'ta tut; **Remote Connections** açma (AGENTS.md kural 7; kaynak: `docs/configuration.md`).
- Kullanıcının dosyalarına, sistemine dokunan kod yazma; yalnız modelleme ve ölçüm.
- **Kısıtlı mod** (`freecad-mcp --restricted` ve eklentide `freecad_mcp_settings.json` içinde
  `"restricted_mode": true`): yalnız beş primitif, sayısal boylar, `Label`, `Placement`. Python, FEM, kütüphane,
  dosya açma ve kaydetme kapalı. İki taraf da ayarlanmalı. İşletim sistemi kum havuzu değildir.
  Kaynak: `docs/restricted-mode.md`.
- Kısıtlı moddayken `execute_code` yoktur: ölçüm için `get_object` ile boyları oku, hacmi elle hesapla ve
  bunun **ölçüm değil hesap** olduğunu raporda yaz.

## Birimler ve eksenler

- Uzunluk mm, birimsiz sayı mm (kaynak: FreeCAD wiki "Units"). Hacim mm³.
- `Part::Box`: ön sol alt köşe yerleşim noktasında; `Length` X, `Width` Y, `Height` Z.
- `Part::Cylinder`: alt yüz merkezi yerleşim noktasında, eksen Z; `Radius`, `Height`.
- `Placement` MCP'de: `{"Base": {"x","y","z"}, "Rotation": {"Axis": {"x","y","z"}, "Angle": derece}}`.
- FEM kuvveti birimli yaz (`"1000 N"`); `execute_code` içinde `Force = 1000` 1 N demektir.

Ayrıntı: `programs/freecad/conventions.md`.

## Doğrulama

Her adımdan sonra ve "bitti" demeden önce `programs/freecad/verify.md` içindeki zorunlu kontroller:
nesne listesi, `isValid()`, katı sayısı, hacim, sınır kutusu, kesici yerleşimleri. Ölçmediğin sayıyı yazma
(`shared/measure-before-claim.md`). Programdan bağımsız kontrol: `cad-verify` skill'i.

## Tuzaklar

- Kesmeden sonra hacim değişmediyse kesici ıskaladı: yerleşimini oku.
- Kesici, kestiği yüzle tam aynı düzlemde bitmesin; boydan boya delikte silindiri iki yandan biraz taşır
  (bizim alışkanlığımız, kaynak belgede yok).
- Betik hatasından sonra belge yarım kalmış olabilir: `get_objects` ile bak ya da `rollback=True` kullan.
- Ekran görüntüsü ölçüm değildir.
- Tam liste: `programs/freecad/known-traps.md`.

## Başvuru

- `skills/cad-freecad/references/tool-reference.md`: araçların parametreleri, örnek çağrılar, hata sözleşmesi.
- `skills/cad-freecad/references/freecad-python-measuring.md`: FreeCAD Python ile ölçüm ve dışa aktarma parçacıkları.
- `skills/cad-freecad/scripts/measure_shape.py`: `execute_code` ile gönderilecek ölçüm betiği.
- `skills/cad-freecad/scripts/rpc_check.py`: FreeCAD dışından XML-RPC bağlantı kontrolü (standart kütüphane).

## İlgili bilgi kartları

Dizin: `knowledge/INDEX.md`. Bu skill belli bir karta bağlı değil; şartnamedeki konuya göre (ör. tolerans,
bağlantı elemanı) ilgili kartı aç.

## Kaynak ve lisans

Yöntem bu hub'da yazıldı (Apache-2.0, `LICENSE`). Araç adları ve davranışlar
[neka-nat/freecad-mcp](https://github.com/neka-nat/freecad-mcp) belgelerinden (MIT, Copyright (c) 2025 Shirokuma
(k tanaka)), okunan sürüm 0.1.33. FreeCAD bilgileri [wiki.freecad.org](https://wiki.freecad.org) ve FreeCAD
kaynak kodundan (FreeCAD LGPL-2.0-or-later). Kod kopyalanmadı; kısa API adları ve komutlar alıntıdır.
