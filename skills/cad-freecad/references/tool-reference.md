# cad-freecad · araç başvurusu

> Durum: taslak (draft). Kaynak: [neka-nat/freecad-mcp](https://github.com/neka-nat/freecad-mcp) sürüm 0.1.33
> (commit 72ec8af, 29 Kasım 2026): `docs/tools.md`, `docs/execution.md`, `docs/configuration.md`,
> `docs/restricted-mode.md`, `src/freecad_mcp/server.py`. Bu makinede denenmedi.

## Araçlar ve parametreler

Parametre adları `server.py` içindeki fonksiyon imzalarından. `include_screenshot` varsayılanı `true`,
`view_name` varsayılanı `"Isometric"`.

| Araç | Parametreler | Not |
|---|---|---|
| `create_document` | `name` | |
| `list_documents` | yok | |
| `reload_document` | `doc_name` | kaydedilmiş belgeyi kapatıp açar; yeniden açma başarısızsa otomatik geri yükleme yok |
| `create_object` | `doc_name`, `obj_type`, `obj_name`, `analysis_name` (isteğe bağlı), `obj_properties` (isteğe bağlı), `include_screenshot`, `view_name` | aşağıya bak |
| `edit_object` | `doc_name`, `obj_name`, `obj_properties`, `include_screenshot`, `view_name` | hata olursa işlem geri alınır |
| `delete_object` | `doc_name`, `obj_name`, `include_screenshot`, `view_name` | |
| `get_objects` | `doc_name`, `include_screenshot`, `view_name` | |
| `get_object` | `doc_name`, `obj_name`, `include_screenshot`, `view_name` | |
| `get_view` | `view_name`, `width`, `height`, `focus_object` | ikisi de boşsa en uzun kenar 1024 px |
| `execute_code` | `code`, `include_screenshot`, `view_name`, `timeout`, `rollback` | GUI iş parçacığında |
| `execute_code_async` | `code` | `job_id` döner |
| `get_async_status` | `job_id` (boşsa geçmiş listesi) | GUI'yi kullanmaz |
| `execute_code_headless` | `code`, `timeout` (varsayılan 600) | ayrı `freecadcmd -c` süreci |
| `get_task_status` | `task_id` (boşsa bekleyen ve son 20 görev) | |
| `get_rpc_status` | yok | GUI'yi kullanmaz |
| `get_parts_list` | yok | [FreeCAD-library](https://github.com/FreeCAD/FreeCAD-library) |
| `insert_part_from_library` | `relative_path`, `include_screenshot`, `view_name` | |
| `run_fem_analysis` | `doc_name`, `analysis_name`, `timeout` (varsayılan 600) ve diğerleri | CalculiX |

`view_name` değerleri: `Isometric`, `Front`, `Top`, `Right`, `Back`, `Left`, `Bottom`, `Dimetric`, `Trimetric`.

## create_object ayrıntısı

`obj_type`, FreeCAD'in C++ tür sisteminde kayıtlı bir tür olmalı (`Part::`, `PartDesign::`, `Fem::` ...).
Python ile yazılmış türlerden yalnız şunlar özel fabrikayla desteklenir (kaynak: `server.py`):

| Tür | Özellikler |
|---|---|
| `Part::Tube` | `InnerRadius`, `OuterRadius`, `Height` (isteğe bağlı; varsayılan 2, 5, 10 mm) |
| `Draft::Circle` | `Radius` |
| `Draft::Rectangle` | `Length`, `Height` |
| `Draft::Polygon` | `FacesNumber`, `Radius` |
| `Draft::Wire` | `Points` (`{x, y, z}` listesi), isteğe bağlı `Closed` |

Draft fabrikaları adı kendisi verir; istenen ad `Label` olur. Sonraki çağrılarda dönen adı kullan. Başka Python
türleri (`Draft::Point`, `Draft::Ellipse` ...) `execute_code` ile kurulur.

Örnek çağrılar (`server.py` içindeki örneklerden):

```json
{"doc_name": "MyCylinder", "obj_name": "Cylinder", "obj_type": "Part::Cylinder",
 "obj_properties": {"Height": 30, "Radius": 10,
   "Placement": {"Base": {"x": 10, "y": 10, "z": 0},
                 "Rotation": {"Axis": {"x": 0, "y": 0, "z": 1}, "Angle": 45}},
   "ViewObject": {"ShapeColor": [0.5, 0.5, 0.5, 1.0]}}}
```

```json
{"doc_name": "MyPart", "obj_name": "Cut", "obj_type": "Part::Cut",
 "obj_properties": {"Base": "Box", "Tool": "Cylinder"}}
```

```json
{"doc_name": "MyPipe", "obj_name": "Pipe", "obj_type": "Part::Tube",
 "obj_properties": {"OuterRadius": 125, "InnerRadius": 115, "Height": 500}}
```

FEM nesneleri `analysis_name` ile analize bağlanır (ör. `Fem::ConstraintFixed`, `Fem::MaterialCommon`,
`Fem::FemMeshGmsh`). FreeCAD 1.x'te ağ boyu `CharacteristicLengthMax/Min`; eski `ElementSizeMax/Min` de kabul edilir.
FEM kuvvetini birimli yaz (`"1000 N"`).

## Özellik ve hata sözleşmesi

Kaynak: `docs/tools.md`, "Property and error contracts".

- Dönüş açıları derece (protokol 2). Sözlük ve null değerler JSON türünü korur.
- Nesne bağlantıları iç adla; alt öğe bağlantısı `[object_name, [subelement, ...]]`.
- Olmayan belge ya da nesne hata verir, boş sonuç değil.
- Başarısız düzenleme işlemini geri alır. Başarısız kurma yeni nesneyi kaldırır; kurulup recompute sonrası geçersiz
  kalan nesne incelemek için durur (`retained_invalid`).

## execute_code ayrıntısı

Kaynak: `docs/execution.md`.

- `execute_code` ve `execute_code_async` kalıcı bir ad alanını paylaşır; `FreeCAD`/`App` ve `FreeCADGui`/`Gui`
  hazırdır. Değişkenler çağrılar arasında kalır, FreeCAD yeniden başlayınca silinir.
- Aynı anda tek betik; üst üste gelen `SCRIPT_BUSY` döner.
- Hata olursa varsayılan olarak hatadan önceki değişiklikler kalır. `rollback=True`: her açık belgede tek işlem,
  hata olursa geri alma denenir. Geri gelmeyenler: ad alanı değişkenleri, yazılan dosyalar, görünüm ayarları,
  açılan ya da kapanan belgeler. Kum havuzu değildir.
- Zaman bütçesi: kuyruk 90 s, çalışma 90 s (ya da `timeout`, en çok 1800 s). Zaman aşımında görev sürer,
  `get_task_status(task_id)` ile izle. `task_id` opak bir metindir, değiştirmeden geri ver.
- Async: işçi iş parçacığında bağımsız OCCT şekilleri kur, belgeye `commit(fn, timeout=120)` ile yaz.
  `commit()` `execute_code` içinden çağrılamaz.
- Headless: betik modüllerini kendisi içe aktarır, belgeyi kendisi açar ve kaydeder (`FreeCAD.openDocument`,
  `doc.save()`, `doc.saveAs()`, `Shape.exportBrep`). Sonra GUI'de `reload_document`. Yürütülebilir dosya
  PATH'te `freecadcmd` aranarak bulunur; Windows'ta gerekirse MCP sunucusuna
  `--freecadcmd "C:\Program Files\FreeCAD 1.1\bin\FreeCADCmd.exe"` (belgedeki örnek; 26.3 yolu bilinmiyor).
  Standart girdi kapalıdır.

## get_rpc_status alanları

Kaynak: `docs/execution.md`, "Listener, readiness, and operation outcomes".

- Dinleyici: `starting`, `running`, `stopping`, `stopped`, `stop_failed`.
- GUI dağıtımı: `healthy`, `queued`, `blocked`, `busy`, `stuck`, `stopped`.
- Ayrıca `version_check` (ok ya da hangi tarafın güncelleneceği), kısıtlı modda `access_policy.mode`,
  çalışan async işlerin kimlikleri. Token hiçbir zaman durumda görünmez.

## mutation_outcome

| Değer | Anlamı |
|---|---|
| `not_started` | işlem çalışmadı |
| `still_running` | çağıran zaman aşımına uğradı; tekrar göndermeden önce görevi izle |
| `rolled_back` | işlem geri alındı, temizlik tamam |
| `retained_invalid` | geçersiz nesne inceleme için bırakıldı |
| `cleanup_incomplete` | geri alma ya da temizlik bitmedi; kalanları incele |
| `partial_or_unknown` | durum değişmiş olabilir; incele |
| `completed` | çalışma bitti; geometriyi onaylamaz |

## Sunucu seçenekleri

Kaynak: `server.py` `main()`, `docs/configuration.md`.

| Seçenek | Anlamı |
|---|---|
| `--only-text-feedback` | isteğe bağlı ekran görüntüleri kapalı |
| `--host` | FreeCAD RPC sunucusunun adresi (varsayılan `localhost`, yalnız IPv4) |
| `--auth-token` | RPC token'ı; tercihen `FREECAD_MCP_TOKEN` ortam değişkeni |
| `--restricted` | kısıtlı mod (eklentide de ayar gerekir) |
| `--freecadcmd` | headless için komut |
| `--transport` | `stdio` (varsayılan), `streamable-http`, `sse` |
| `--listen-host`, `--listen-port`, `--listen-token`, `--allowed-host`, `--allow-insecure-remote` | yalnız HTTP taşımaları için |

Bu hub stdio ve localhost kullanır; uzak bağlantı ve HTTP taşıması kapsam dışı.
