# build123d · kurallar ve gelenekler

Durum: taslak (draft).

## Birimler

- Bu hub'da birim **mm**. build123d sayılara birim bağlamaz; mm varsayılandır (kaynak: build123d-mcp `llms.md`,
  "All units are millimetres by default").
- `export_step` varsayılan olarak `unit=Unit.MM` yazar (bu makinede `inspect.signature(export_step)` ile görüldü,
  build123d 0.13.0). Başka birim gerekmedikçe değiştirme.
- MCP oturumunda `MM=1`, `CM=10`, `IN=25.4` gibi sabitler hazır gelir (bu makinede `execute` çıktısında görüldü).
  İnç ölçülü bir çizimde `2 * IN` yaz, elle çevirme.
- Kütle için `measure` aracına `density` (g/cm3) ya da `material` (`steel`, `aluminum`, `pla` ...) verilir (kaynak: `llms.md`).

## Eksenler ve düzlemler

- Z yukarı. Taban `Plane.XY`, ön görünüş `Plane.XZ`.
- `Box`, `Cylinder` gibi ilkeller varsayılan olarak **merkezde** durur: `Box(40, 30, 10)` X -20..20, Y -15..15,
  Z -5..5 kaplar (bu makinede ölçüldü).
- Tabanı Z=0'a oturtmak için `align` kullan: `Box(40, 30, 10, align=(Align.MIN, Align.MIN, Align.MIN))` 0..40, 0..30,
  0..10 kaplar (bu makinede ölçüldü).
- Konum ve dönüş: `Pos(x, y, z) * şekil`, `Rot(x_derece, y_derece, z_derece) * şekil`.

## Adlandırma

- Değişken ve parametre adları İngilizce, `snake_case` ya da büyük harf sabit: `plate_thickness = 5.0  # mm`.
- MCP oturumunda parçayı hemen kaydet: `show(part, "part")`. Montajda her parça kendi adıyla: `show(frame, "frame")`.
  `measure`, `validate`, `export` bu adla çalışır (kaynak: `llms.md`, "Multi-object sessions").
- Dosya adları hub kuralıyla: küçük harf, kebab-case ya da `snake_case` betik adı (`block_with_hole.py`), çıktı `out/` altında.

## Parametreler

- Her sayı betiğin başında, birimiyle, adlı bir parametre bloğunda durur. Koordinatlar parametrelerden türetilir.
  Böylece bir değişiklik tek sayıdır (kaynak: upstream b123d-modeling skill, "Author for editability").
- Yapım sırası: ana gövde → ikincil özellikler (delik, cep, nervür) → son işlemler (fillet, pah).
- Beklenen hacmi ve sınır kutusunu modellemeden önce hesapla ve betiğe yaz; ölçümle karşılaştır.

## Dışa aktarma

- Teslim biçimi STEP (kesin geometri). STL yalnız baskı ve önizleme için.
- Düz Python: `export_step(part, "out/parca.step")`, `export_stl(part, "out/parca.stl")`.
- MCP: `export(filename="out/parca.step", format="step", object_name="part")`; `format="step,stl"` ikisini birden yazar.
  Göreli yol sunucunun çalışma klasörüne göre çözülür: bu makinede `out/mcp_block.step` sunucunun başlatıldığı klasörün
  altına yazıldı (8 Aralık 2026). Ajan proje kökünde açıksa bu proje kökü olur.
- `out/` klasörü `.gitignore` içinde: STEP, STL çıktıları depoya girmez. Depoya giren, parçayı üreten betiktir.
