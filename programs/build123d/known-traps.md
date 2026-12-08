# build123d · bilinen tuzaklar

Durum: taslak (draft). Her tuzakta kaynak ya da "bu makinede görüldü" var.

## Kurulum

| Tuzak | Belirti | Çözüm | Kaynak |
|---|---|---|---|
| İlk başlatma uzun | ajan sunucuyu başlatırken zaman aşımı | önce `uv tool run --python 3.12 build123d-mcp@latest --version` (bu makinede ilk sefer 54 s, 99 paket) | bu makinede görüldü, 8 Aralık 2026 |
| İki ayrı build123d | MCP içinde build123d 0.13.0, senin `pip install` ettiğin sürüm başka (son sürüm v0.14.0) | bir API iki yolda farklı davranırsa önce iki sürümü karşılaştır: MCP'de `version` aracı, Python'da `build123d.__version__` | build123d-mcp `pyproject.toml` (`build123d>=0.10,<0.14`), gumyr/build123d son sürüm etiketi |
| Windows konsolunda Türkçe | `UnicodeEncodeError: 'charmap' codec can't encode character` | betik başında `sys.stdout.reconfigure(encoding="utf-8", errors="replace")` ya da ortam değişkeni `PYTHONUTF8=1` (cmd: `set PYTHONUTF8=1`, PowerShell: `$env:PYTHONUTF8=1`) | bu makinede görüldü ve iki çözüm de denendi, 8 Aralık 2026 |
| `install_skill` hub dosyalarına yazar | `target="agents-md"` hedefi `AGENTS.md` dosyasına, `target="claude"` hedefi `.claude/skills/` altına yazar; bu hub'da ilki elle yazılan tek kaynak, ikincisi üretilen klasör | bu hub'da `install_skill` çağırma; upstream skill'i MCP kaynağı olarak oku (`build123d://skill/modeling`) | build123d-mcp `server.py`, `install_skill` açıklaması |

## Modelleme

| Tuzak | Belirti | Çözüm | Kaynak |
|---|---|---|---|
| İlkeller merkezde | parça beklediğin yerde değil; kısa bir delik silindiri boydan boya geçmiyor | `Box(40,30,10) - Cylinder(4, 5)` hacmi 11748.6726 çıktı (beklenen 11497.3452); silindir yüksekliği blok kalınlığına eşit ya da büyük olsun, ya da `BuildPart` içinde `Hole(4)` | bu makinede ölçüldü |
| Çıkarma ıskaladı | hacim değişmedi, yüz sayısı aynı (blok 12000 mm3, 6 yüz) | her boolean'dan sonra hacmi ve yüz sayısını kontrol et | bu makinede ölçüldü (silindir `Pos(100,0,0)` ile bloğun dışındayken) |
| Hata sessiz değil ama durum korunur | MCP `execute` hata verince önceki şekil yerinde kalır | hata sonrası `last_error` ile satırı bul, küçük adımla tekrar dene | `llms.md`, "execute" |
| Fillet başarısız | fillet hatası | yarıçap yerel geometri için büyük ya da kenar seçimi yanlış: yarıçapı küçült, daha az kenar seç | upstream b123d-modeling skill, "Pitfalls" |
| Seçici indeksleri kararsız | `.faces()[3]` yeniden kurulumdan sonra başka yüzü seçer | sıralı seçici kullan: `.faces().sort_by(Axis.Z)[-1]`; MCP'de `resolve` aracı ile doğrula | upstream b123d-modeling skill, "Pitfalls" |
| Çakışık yüzler kaynaşmaz | iki gövde tam aynı düzlemde birleşince geçersiz sonuç | eklenen özelliği biraz gövdeye gömerek kur | `llms.md`, "Common mistakes" |
| `show()` referans tutar | kayıttan sonra değiştirdiğin şekil kayıttaki şekli de değiştirir | dondurmak için yeni adla tekrar `show()` | upstream b123d-modeling skill, "Pitfalls" |

Not: upstream b123d-modeling skill `Box(...) + Cylinder(...)` sonucunun kaynaşmamış bir `ShapeList` olduğunu söylüyor.
Bu makinede build123d 0.13.0 ile `Box(10,10,10) + Cylinder(2,20)` bir `Part` döndürdü, hacmi 1125.664 mm3. Sürüme bağlı
olabilir: hangi durumda olursa olsun sonucu `measure` ile kontrol et.

## Ölçüm

| Tuzak | Belirti | Çözüm | Kaynak |
|---|---|---|---|
| Render kanıt değildir | görüntü doğru, geometri yanlış | önce `measure`, sonra `render_view` | `llms.md`, "Common mistakes" |
| `is_valid` tek başına yetmez | geçerli ama birden çok katı | katı sayısını da kontrol et (`measure.py` "tek katı" kontrolü, MCP `validate` içinde `n_solids`) | `llms.md`, "validate" |
| Konsolda bozuk birim işareti | MCP çıktısında `mm³`, `×` karakterleri bu makinedeki elle yazılmış istemcide bozuk göründü | sayılar etkilenmez; JSON alanlarını oku | bu makinede görüldü |

## Dışa aktarma

| Tuzak | Belirti | Çözüm | Kaynak |
|---|---|---|---|
| Geçersiz katı dışa aktarılır | STEP alıcı programda açılmaz | dışa aktarmadan hemen önce `validate`; FAIL ise upstream b123d-repair skill | `llms.md`, "validate" |
| `validate` PASS, `export` uyarı | çakışık yüz, teğete yakın birleşim, büyük içe aktarma | `export` son sözdür; önce deneme yoluna aktar | `llms.md`, "validate" |
| Sandbox'ta dosya açılmaz | `open`, `os`, `pathlib` engelli hatası | dosyayı `export`, `import_cad_file` araçlarıyla yaz ve oku | `llms.md`, "Sandbox" |
| Göreli yol | STEP beklenmedik klasöre gider | göreli yol sunucunun çalışma klasörüne göre; `export` yanıtındaki tam yolu oku | bu makinede görüldü |

## Tuzak kaydı biçimi

Yeni tuzak bir tablo satırıdır: `Tuzak | Belirti | Çözüm | Kaynak`. Kaynak ya "bu makinede görüldü, <tarih>" (ölçülen
sayı ile) ya da dosya veya URL'dir. Kaynaksız satır eklenmez.
