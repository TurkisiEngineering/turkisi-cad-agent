# Upstream b123d skill'leri: ne zaman hangisi

Kaynak: https://github.com/pzfreo/build123d-mcp `src/build123d_mcp/skills/` (Apache License 2.0), 8 Aralık 2026'da
okundu. Bu dosya özet ve yönlendirmedir; skill'in tamamı için kaynağı oku. Kısa alıntılar tırnak içinde, kaynaklı.

MCP bağlıyken her biri `build123d://skill/<ad>` kaynağı olarak okunabilir (8 Aralık 2026 `resources/list` yanıtında vardı).

## b123d-modeling · yeni parça

Kaynak: `src/build123d_mcp/skills/b123d-modeling/SKILL.md` (yaklaşık 490 satır). MCP: `build123d://skill/modeling`.

Ne zaman: metinden, çizimden (görüntü, PDF), şartnameden ya da STEP/STL'den 3B parça veya montaj kurulacaksa.

Özet:

- Adım 0: `reset()`, `execute("from build123d import *")`, kod yazmadan önce `build123d://quickref`. Bağlantı elemanı,
  rulman, diş varsa `build123d://bd_warehouse`.
- Adım 1: modellemeden önce şartnameyi adlı parametre bloğuna çevir. Çizimde basılı ölçü otoritedir; piksel ölçüsü
  basılı ölçünün yerine geçmez. Belirsiz ölçüde kullanıcıya sor.
- Adım 2: her `execute` bir özellik ya da bir boolean. `show(part, "part")` ile hemen kaydet. Düzenlenebilir yaz:
  "a design to edit, not a shape to render" (b123d-modeling). Sıra: gövde → ikincil özellikler → son işlemler.
- Adım 3: önce sayıyla doğrula, sonra görüntüyle.
- Adım 4 ve 5: deneyler için snapshot; ağır yapımlar (diş, dişli, çok fillet) için ayrı tarif.
- Adım 6: son `measure`, `validate("part")`, `export`, temiz yeniden üretim betiği (`scripts/<part>.py`), gerekirse
  `analyze_printability`, `design_audit`.

## b123d-edit · var olanı değiştirmek

Kaynak: `src/build123d_mcp/skills/b123d-edit/SKILL.md`. MCP: `build123d://skill/edit`.

Ne zaman: "5 mm uzat", "delikleri içeri al", "havşa ekle", "nervürü kaldır", "şu parçaya uydur" gibi istekler.

Özet: önce taban çizgisini ölç ve kaydet (Adım 0), isteği kod niyetine çevir, değişecek kodu bul, tek açık değişiklik
yap, farkı ölçerek kanıtla (beklenen hacim farkı, değişmemesi gereken ölçüler), regresyon kanıtını sakla. Amaç
B-rep'i yontmak değil, gözden geçirilebilir bir kod değişikliği.

## b123d-repair · geçersiz katı

Kaynak: `src/build123d_mcp/skills/b123d-repair/SKILL.md`. MCP: `build123d://skill/repair`.

Ne zaman: `validate()` ya da `export()` FAIL verirse, bozuk gelen bir STEP içe aktarıldıysa.

Özet: önce teşhis, sonra ucuzdan pahalıya bir "merdiven": ShapeFix → temiz boolean ile yeniden hesap →
bozuk yüzü kaldırma (defeature) → ince yüz cerrahisi → yalnız mesh kapısında kalan hatalar. Her denemeden sonra
dışa aktarma kapısıyla doğrula, `validate()` tek başına yetmez. Bozuk bir içe aktarmayı düzenlemeden önce onar.

## b123d-drawing · teknik resim

Kaynak: `src/build123d_mcp/skills/b123d-drawing/SKILL.md`. MCP: `build123d://skill/drawing`.

Durum: `server.py` içindeki `install_skill` açıklaması drawing için "DEPRECATED" diyor; çizim üretimi draftwright
projesine taşınıyor. Bu hub'da teknik resim için önce `technical-drawing` skill'ine bak.

Özet: iki yol, önce otomatik `make_drawing` (dört görünüş SVG + DXF, ölçüler, ISO 7200 antet), gerekirse
`build_drawing` ile düzenlenebilir çizim; sonra doğrulama ve yeniden üretim betiği.

Açık: draftwright'ın kendi skill'i bu hub'a bağlanmadı, yayında bakılacak.
