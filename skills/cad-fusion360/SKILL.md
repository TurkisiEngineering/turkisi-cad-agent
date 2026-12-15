---
name: cad-fusion360
description: Modelling procedure for Autodesk Fusion 360 through the fusion360-mcp-server (Fusion360MCP add-in plus uvx MCP server, Fusion must be running). Covers connecting, the tool groups, the numbers-first one-operation-per-call loop, centimetre units, timeouts and verification by measuring. Use when the user mentions Fusion 360, Fusion or Autodesk Fusion (Fusion ile parça, Fusion modeli, Fusion'da çiz).
status: draft
---

# cad-fusion360

> Durum: taslak (draft). Hub'da yazıldı, çünkü kaynak repoda skill yok. Dayanak: fusion360-mcp-server
> (`README.md`, `AGENTS.md`, `src/fusion360_mcp/tools.py`, `addon/`, commit `19b9f1e`) ve Autodesk Fusion API
> belgesi. Bu skill henüz Fusion'a karşı denenmedi; ilk doğrulama `programs/fusion360/smoke-test.md` ile yapılır.

Amaç: Fusion 360'ta fusion360-mcp-server üzerinden bir parçayı sayılarla planlayıp, adım adım kurup, ölçerek
teslim etmek.

## Ne zaman kullanılır

- Kullanıcı Fusion 360, Fusion ya da Autodesk Fusion dediğinde.
- Bir parça Fusion'da kurulacak, düzenlenecek, ölçülecek ya da STEP / STL olarak dışa aktarılacaksa.
- Başka bir programın skill'i yüklüyse bu skill yüklenmez (`AGENTS.md` kural 1).

Önce kontrol: `programs/fusion360/mcp.json` `"status": "active"` mi? Değilse MCP sunucusu bu hub'da
henüz doğrulanmamıştır; kullanıcıya söyle ve kurulum için `programs/fusion360/install-windows.md` göster
(`AGENTS.md` kural 6).

## Girdi

- Şartname: ölçüler mm, toleranslar, malzeme, çıktı biçimi. Yoksa önce `design-spec` skill'i.
- Program kartı: `programs/fusion360/PROGRAM.md` (birim `cm`, sınırlar, birincil kaynaklar).
- Kurallar: `programs/fusion360/conventions.md`. Tuzaklar: `programs/fusion360/known-traps.md`.
- Araç listesi: `skills/cad-fusion360/references/tools.md`.

## Ajan nasıl bağlanır

```
ajan ←(stdio MCP)→ uvx fusion360-mcp-server --mode socket ←(TCP localhost:9876)→ Fusion360MCP eklentisi → Fusion
```

- Fusion açık, bir tasarım açık ve eklenti çalışıyor olmalı (Shift+S → Add-Ins → Fusion360MCP → Run). TEXT
  COMMANDS'ta `[MCP] Server listening on localhost:9876` görünür (README).
- Eklenti Fusion açılışında kendiliğinden başlamaz (`addon/Fusion360MCP.manifest`, `"runOnStartup": false`).
- İlk çağrı her zaman `ping`. Beklenen: `{"ok": true, "status": "pong"}` (README). `ping` Fusion API'ye
  dokunmaz; Fusion'ın modelleme yapabildiğini göstermez.
- "Not connected" gelirse eklenti çalışmıyordur (`AGENTS.md`). Port tanısı:
  `python skills/cad-fusion360/scripts/check_addin.py`.

## Birimler

- **Bütün araç uzunlukları santimetre** (README: "All Fusion API units are centimeters"; `tools.py`
  şemaları: `z_offset`, `center_x` ... "(cm)"; `get_bounding_box` "Returns min, max, size, and center in cm").
- Autodesk API belgesi de uzunlukları her zaman cm, açıları her zaman radyan sayar (Basic Concepts sayfası,
  `https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/BasicConcepts_UM.htm`).
- Araçların açı parametreleri ise **derece**; eklenti radyana çevirir (`tools.py`, `command_handler.py`).
- Şartname mm ise her uzunluğu 10'a böl: 40 mm → `4.0`, Ø8 → `diameter=0.8`, `draw_circle` yarıçap alır: `0.4`.
- Birimi kendisi alanlar: `create_parameter` (`unit`), `create_box_parametric` (`'56 mm'` ifadesi), `import_mesh`.
- `deltas` kütleyi gram verir (`mass_g_*`). Hacmin cm³ dönmesi beklenir; Açık: ilk ölçümde teyit edilecek.
- Raporu mm ile yaz, yanına aracın cm değerini koy.

## Araç grupları

README'deki 93 araç, 17 grup: Scene & Query, Design Type Safety, Sketching, Features, Body Operations,
Direct Primitives, Surface Operations, Sheet Metal, Construction Geometry, Assembly, Inspection & Analysis,
Appearance, Parameters, Import / Export, CAM / Manufacturing, Code Execution, Perception.
Tam liste ve parametreler: `skills/cad-fusion360/references/tools.md`.

İlk parça için yeten araçlar (adlar README'deki gibi):

| İş | Araç |
|---|---|
| bağlantı | `ping` |
| durum okuma | `get_scene_info`, `get_object_info`, `get_design_type` |
| eskiz | `create_sketch`, `draw_rectangle`, `draw_circle`, `draw_line` |
| özellik | `extrude`, `create_hole`, `fillet` |
| ad verme | `rename_body` |
| ölçüm | `get_bounding_box`, `get_physical_properties`, `measure_distance` |
| görsel kontrol | `render_view` |
| dışa aktarma | `export_step`, `export_stl`, `export` |

Parametrik ölçüler için `create_parameter` + `create_box_parametric`. `create_box`, `create_cylinder` geçmişsiz
primitiflerdir (README "Direct Primitives"). `execute_code` son çaredir: kısa (~15 satır altı), döngüsüz
(`AGENTS.md`); her şeyi çalıştırabildiği için kullanıcıya ne çalıştırdığını göster.

## Adımlar: çalışma döngüsü

1. **Önce sayılar.** Şartnameden her özelliğin ölçüsünü mm ve cm olarak, bittiğinde beklenen bbox ve
   hacmi hesapla. Delikli blok için: `python skills/cad-fusion360/scripts/expected_block.py L W H D`.
2. **Ortamı oku.** `ping`, sonra `get_design_type` (`parametric` olmalı; değilse kullanıcıya sor,
   `set_design_type parametric`), sonra `get_scene_info` (boş mu, ne var).
3. **Her çağrıda tek işlem.** Birden çok işlemi tek çağrıda yapmak eklentiyi çökertir (README "Notes").
   Üç benzer özellik = üç ayrı çağrı (`AGENTS.md`).
4. **Yanıtı oku.** `ok` ve `deltas`: gövde sayısı ve kütle beklenen yönde değişti mi. Hata yoksa işlem doğru
   oldu sanma (`AGENTS.md` "Verify after each step").
5. **Adlandır.** Yeni gövdeyi `get_scene_info` ile bul, `rename_body` ile anlamlı ad ver; sonraki çağrılarda
   `body_name` kullan, `body_index` değil (`AGENTS.md`).
6. **Ölç.** Özellik bitince `get_bounding_box`, parça bitince `get_physical_properties accuracy=high`.
7. **Şartnameyle karşılaştır.** Beklenen, ölçülen, fark tablosu (`programs/fusion360/verify.md`).
8. **Düzelt.** Fark varsa nedenini bul (birim, profil, yön); `undo` ya da hedefli düzeltme; sonra 6'ya dön.
   `delete_all` yalnız kullanıcı açıkça isterse.
9. **Görsel kontrol** mantıklı bir noktada `render_view` ile (yanıt 200 KB ile 2 MB, sık çağırma, `AGENTS.md`).
10. **Dışa aktar** `export_step body_name=... file_path=...`, yanıttaki `file_path`'i raporla.

### Örnek: 40 x 30 x 10 mm blok, Ø8 boydan boya delik

```
create_sketch plane=xy
draw_rectangle width=4.0 height=3.0 origin_x=0 origin_y=0      # köşe (0,0), karşı köşe (4,3)
extrude height=1.0 operation=new_body direction=positive
get_scene_info                                                 # yeni gövdenin adı
rename_body body_name=<ad> new_name=blok
create_hole body_name=blok diameter=0.8 depth=1.5 face_selection=top center_x=2.0 center_y=1.5
get_bounding_box name=blok                                     # beklenen size [4.0, 3.0, 1.0]
get_physical_properties body_name=blok accuracy=high           # beklenen 11.4973 cm³ = 11497.35 mm³
```

- `draw_rectangle` köşeden çizer (`command_handler.py`). Bir eskizde tek kapalı şekil tut: `extrude`
  varsayılan olarak `profile_index=0` alır, iki bölgeli eskizde yanlış bölgeyi seçebilir.
- `create_hole` çap alır, merkez model koordinatıdır, yalnız verilen gövdeyi keser (`command_handler.py`).
  Derinliği kalınlıktan büyük ver; uç konisinin derinliğe dahil olup olmadığı bilinmiyor, hacim ölçümü belirler.

## Doğrulama

- Zorunlu kontroller ve rapor biçimi: `programs/fusion360/verify.md`. Genel ilke: `shared/measure-before-claim.md`.
- Ölçülmeyen değer "ölçülmedi" diye yazılır. `ok: true` tek başına bir şey kanıtlamaz.
- Kesme (delik, cep) hacmi düşürmelidir; düşürmediyse ıskalamıştır. Boolean sonrası `body_count_delta: 0` ve
  `mass_g_delta: 0` ise işlem olmamıştır, tekrar etmeden önce `check_interference` (`AGENTS.md`).
- Kütleyi üç basamak kaymış görürsen birim hatasıdır (mm verildi, cm beklendi) (`AGENTS.md`).
- Bağımsız inceleme için: `cad-verify`, `design-review` skill'leri.

## Tuzaklar

Kaynakta yazılı olanlar. Tam tablo: `programs/fusion360/known-traps.md`.

- **Zaman aşımı**: köprü 30 s sonra komutu iptal eder, istemci 45 s bekler, `TIMEOUT` döner (README "Notes",
  `connection.py`).
- **Zaman aşımından sonra değiştiren komutu tekrar etme.** Sunucu değiştiren komutları hiç tekrar etmez,
  çünkü uygulanmış olabilirler. Önce `get_scene_info`, sonra karar (README "Notes", `connection.py`).
- Komutlar zaman aşımına uğruyorsa Fusion'da açık bir diyalog ya da ağır hesap olabilir (`AGENTS.md`).
- **Tasarım tipi**: parametrik / direct. `undo` aracı direct moda geçişe karşı korumalıdır (öncesi ve sonrası
  bakar, gerekirse yeniden yapar); kazara direct modda `set_design_type parametric` (README).
- **Socket'te kimlik doğrulama yok**: yalnız localhost. `FUSION_MCP_HOST=0.0.0.0` yapma; README yalnız güvenli
  yerel ağda izin verir, bu hub'da hiç yapılmaz (`AGENTS.md` kural 7).
- **(2026+)** işaretli araçlar yeni Fusion ister (`auto_constrain`, `create_ucs`, `compare_meshes`, `set_color`).
- `extrude direction=negative` davranışı açık (bkz. known-traps); ilk parçalarda `positive` ya da `symmetric`.
- Eklenti logu: `%USERPROFILE%\fusion360mcp.log` (README `~/fusion360mcp.log`).

## Yanıt ve hata biçimi

`ok`, `deltas`, `error_kind` (`PROFILE_NOT_CLOSED`, `BODY_NOT_FOUND`, `TIMEOUT` ...) ve her birinde ilk adım:
`skills/cad-fusion360/references/responses-and-errors.md`.

## İlgili bilgi kartları

Dizin: `knowledge/INDEX.md`. Yalnız göreve uyan kartı aç (ör. delik ve vida için `fastening-joining`, 3B baskı
için `dfm-additive`).
Kart `stub` ise sayısını kullanma, kullanıcıya söyle. Kart `draft` ise sayıyı satırındaki kaynakla birlikte
kullan; "(tek kaynak)" işaretli satırı kullanıcıya ayrıca bildir.

## Kaynak ve lisans

Araç adları, araç listesi, kurulum adımları, zaman aşımı ve tasarım tipi notları:
[faust-machines/fusion360-mcp-server](https://github.com/faust-machines/fusion360-mcp-server) (`README.md`,
`AGENTS.md`, `src/fusion360_mcp/`, `addon/`), MIT, Copyright (c) 2025 Faust Network, Inc. Birimler: Autodesk
Fusion API belgesi (Basic Concepts). Bu skill metni hub'ındır (Apache 2.0, `LICENSE`).
