---
name: cad-build123d
description: Hub procedure for modelling with build123d, the Python CAD library, either through the build123d-mcp server (execute, measure, validate, export) or as a plain Python script measured with scripts/measure.py. Points to the upstream b123d skills for detail. Use when the user mentions build123d, Python CAD, build123d-mcp or a scripted parametric model (Python ile parça, kodla CAD, betikle model, STEP ölç).
status: draft
---

# cad-build123d

Bu skill ince bir yönlendiricidir: hangi yolu seçeceğini, çalışma döngüsünü ve hangi upstream skill'i ne zaman
yükleyeceğini söyler. Ayrıntılı modelleme tarifi upstream skill'lerdedir (build123d-mcp reposu).

## Ne zaman kullanılır

- Kullanıcı build123d, build123d-mcp, "Python ile parça", "kodla CAD" diyor.
- Parametrik, betikle üretilecek, STEP teslim edilecek bir parça isteniyor ve program build123d.
- Bir STEP dosyasının hacmi, sınır kutusu, geçerliliği build123d ile ölçülecek.

Başka bir CAD programı adı geçiyorsa bu skill'i yükleme (`AGENTS.md`, kural 1).

## Girdi

- Program kartı: `programs/build123d/PROGRAM.md` (birim mm, iki yol, sınırlar).
- Tasarım için ölçü, tolerans ve ilgili malzemeyi `design-spec` ile kaydet.
  Salt ölçüm veya görsel istendiğinde `shared/workflow.md` içindeki `existing` rotasını izle.
- MCP durumu: `programs/build123d/mcp.json` (`"status": "active"` ise MCP yolu açık).

## İki yol: hangisi ne zaman

| Yol | Nasıl | Seç |
|---|---|---|
| A · MCP | `build123d` sunucusu (build123d-mcp): `reset`, `execute`, `measure`, `validate`, `render_view`, `export` | varsayılan. Araçlar ajanda görünüyorsa bunu kullan: adım adım kurulum, her adımda ölçüm, görüntü |
| B · Python | `.py` betiği yaz, `python betik.py` ile çalıştır, STEP'i `skills/cad-build123d/scripts/measure.py` ile ölç | MCP bağlı değilse, CI'da, ya da A ile bitmiş parçanın tekrar üretilebilir son betiği için |

A ile çalışırken bile parça sonunda bir betik olarak kaydedilir (B'nin çıktısı). Depoya giren betiktir, STEP değil.

## Adımlar: çalışma döngüsü

1. **Önce sayılar.** Şartnameyi adlı bir parametre bloğuna çevir (mm). Beklenen hacmi, sınır kutusunu ve katı
   sayısını elle hesapla ve yaz. Belirsiz ölçü varsa sor, tahmin etme.
2. **Küçük adımlarla kur.** Bir `execute` çağrısında bir özellik ya da bir boolean. Parçayı hemen kaydet:
   `show(part, "part")`. İlk çağrı `from build123d import *` içerir; oturum boş başlar.
3. **Her adımdan sonra ölç.** `measure("part")`: hacim ve yüz sayısı beklendiği gibi değişti mi. Değişmediyse
   boolean ıskaladı. Görüntü ancak sayılar tuttuktan sonra (`render_view`).
4. **Riskli adımdan önce** `save_snapshot("ad")`; bozulursa `restore_snapshot("ad")`.
5. **Doğrula.** `validate("part")`: PASS ve `n_solids` 1 olmalı. FAIL ise b123d-repair (aşağıda).
6. **Betiği kaydet.** Parametreler ve yapım adımlarını iş klasöründe revizyonlu `.py` dosyasına yaz.
   Koordinatörün `shared/workflow.md` uyarınca doğrulama ve bağımsız incelemeyi başlatmasını sağla.
7. **STEP istenirse** onaylı revizyonu `step-exchange` ile aktar. MCP'de `export`, Python'da
   `export_step` kullan. Yeni belgede tekrar ölç. `skills/cad-build123d/scripts/measure.py` ile hacmi
   ve sınır kutusunu karşılaştır. Kritik özellikleri ayrıca kontrol edip çıktı incelemesine bırak.

Hata olursa: `last_error` (satır ve kod parçası), `repair_hints` (öneri). Hata sonrası önceki şekil korunur.

## Hangi upstream skill, ne zaman

| İş | Upstream skill | MCP kaynağı |
|---|---|---|
| Yeni parça ya da montaj, çizimden parça | b123d-modeling | `build123d://skill/modeling` |
| Var olan modeli ya da betiği değiştirmek | b123d-edit | `build123d://skill/edit` |
| `validate` ya da `export` FAIL, bozuk içe aktarılmış STEP | b123d-repair | `build123d://skill/repair` |
| 2B teknik resim | b123d-drawing (sunucu kodunda "DEPRECATED", çizim draftwright'a taşınıyor) | `build123d://skill/drawing`; bu hub'da önce `technical-drawing` skill'i |

Nasıl yüklenir:

- **MCP bağlıysa:** ilgili kaynağı oku (yukarıdaki `build123d://skill/...` adresi). Bu adresler 8 Aralık 2026'da
  `resources/list` yanıtında vardı. API sözdizimi için önce `build123d://quickref`, seçiciler için `build123d://selectors`.
- **MCP yoksa:** repo yolundan oku: `https://github.com/pzfreo/build123d-mcp/tree/main/src/build123d_mcp/skills/b123d-modeling/SKILL.md`
  (diğerleri aynı klasörde `b123d-edit`, `b123d-repair`, `b123d-drawing`).
- **`install_skill` aracını bu hub'da çağırma.** `target="agents-md"` hedefi `AGENTS.md`'ye, `target="claude"` hedefi
  `.claude/skills/` altına yazar (kaynak: build123d-mcp `server.py`). Bu hub'da ilki elle yazılan tek kaynak, ikincisi
  üretilen klasör. Başka bir projede kullanılabilir.

Upstream skill'ler MCP araçlarını varsayar. Yol B'de aynı mantığı uygula: `measure` yerine `measure.py`,
`validate` yerine `is_valid` + tek katı kontrolü.

## Birimler ve eksenler

- mm, Z yukarı. `export_step` varsayılan birimi mm.
- `Box`, `Cylinder` merkezde durur: `Box(40, 30, 10)` X -20..20, Y -15..15, Z -5..5. Tabanı Z=0'a oturtmak için
  `align=(Align.MIN, Align.MIN, Align.MIN)`.
- Ayrıntı: `programs/build123d/conventions.md`.

## Doğrulama

Zorunlu kontroller ve rapor tablosu: `programs/build123d/verify.md`. Özet: beklenen sayılar önceden yazılı, hacim
%1 içinde, sınır kutusu tutuyor, tek katı, geçerli, teslim edilen STEP yeniden ölçülmüş. Ölçülmeyen satır
"ölçülmedi" yazılır, geçti sayılmaz (`shared/measure-before-claim.md`).

Referans parça: 40 x 30 x 10 mm blok, Ø8 boydan boya delik. Beklenen hacim 12000 - pi * 16 * 10 = 11497.3452 mm3.
8 Aralık 2026'da hem MCP `measure` hem `measure.py` 11497.3452 mm3, kutu 40 x 30 x 10 mm, `validate` PASS verdi.
Betik: `programs/build123d/examples/block_with_hole.py`.

## Tuzaklar

- Merkezde duran kısa bir delik silindiri boydan boya geçmez: `Box(40,30,10) - Cylinder(4, 5)` hacmi 11748.6726 çıktı.
  Silindir yüksekliği en az kalınlık kadar olsun ya da `BuildPart` içinde `Hole(r)`.
- Iskalayan çıkarma hata vermez: hacim ve yüz sayısı aynı kalır. Her boolean'dan sonra ölç.
- MCP `execute` sandbox'tır: `open`, `os`, `pathlib`, `subprocess` engelli. Dosyayı `export` ve `import_cad_file` ile yaz, oku.
- MCP içindeki build123d (0.13.0) ile `pip install build123d` sürümü farklı olabilir (son sürüm v0.14.0).
- Windows konsolunda Türkçe çıktı `UnicodeEncodeError` verir: `sys.stdout.reconfigure(encoding="utf-8")`.
- Render kanıt değildir; `is_valid` tek başına yetmez (katı sayısına da bak).
- Tam liste: `programs/build123d/known-traps.md`.

## Başvuru

- `skills/cad-build123d/references/mcp-tools.md`: 8 Aralık 2026'da `tools/list` ile alınan 48 aracın gruplu listesi ve kaynaklar.
- `skills/cad-build123d/references/upstream-skills.md`: dört upstream skill'in kısa özeti, ne zaman hangisi.
- `skills/cad-build123d/scripts/measure.py`: STEP ölçer.
- Kurulum ve duman testi: `programs/build123d/install-windows.md`, `programs/build123d/smoke-test.md`.

## İlgili bilgi kartları

Dizin: `knowledge/INDEX.md`. build123d'ye özel kart yok; parçanın konusuna göre kart aç (örnek: 3B baskı için
`dfm-additive`, delik ve toleranslar için `tolerancing`). Kartın güncel durumunu dizinden kontrol et.
Sayıyı yalnız "Sayılar" satırından birim ve kaynağıyla al. Stub karttan sayı alma.

## Kaynak ve lisans

build123d: https://github.com/gumyr/build123d (Apache License 2.0). build123d-mcp ve b123d skill'leri:
https://github.com/pzfreo/build123d-mcp (Apache License 2.0). Bu skill upstream skill'leri kopyalamaz, yalnız
yönlendirir ve kısa özet verir; araç adları ve davranışlar build123d-mcp 0.3.91 ile bu makinede denendi.
