# build123d · doğrulama

Durum: taslak (draft).

## Ölçüm araçları

| Yol | Araç | Ne verir | Durum |
|---|---|---|---|
| MCP | `measure(object_name="part")` | hacim, alan, sınır kutusu, topoloji (yüz, kenar, köşe), kütle merkezi, atalet, yüzey envanteri (silindir çapı ve ekseni) | bu makinede denendi |
| MCP | `validate(object_name="part")` | `PASS`/`FAIL`, `n_solids`, `watertight_manifold`, `brep_valid`, `reasons`, `warnings` | bu makinede denendi |
| MCP | `health_check` | render ve dışa aktarma bağımlılıkları çalışıyor mu | bu makinede denendi |
| MCP | `find_holes`, `find_bosses`, `find_countersinks`, `cross_sections`, `analyze_printability`, `compare` | özellik bulma, kesit alanları, baskı uygunluğu, karşılaştırma | kaynak: `llms.md` ve `tools/list`, bu makinede çağrılmadı |
| Python | `skills/cad-build123d/scripts/measure.py <dosya.step>` | katı sayısı, `is_valid`, hacim, alan, sınır kutusu, yüz ve kenar sayısı; `--expect-volume`, `--expect-bbox`, `--tol` ile karşılaştırma ve çıkış kodu | bu makinede denendi |
| Python | `part.volume`, `part.area`, `part.bounding_box()`, `part.is_valid`, `part.solids()` | betik içinde aynı ölçüler | bu makinede denendi |

## Zorunlu kontroller

Bir parça "bitti" denmeden önce:

1. **Beklenen sayılar önceden yazılı:** hacim (elle hesap), sınır kutusu, katı sayısı.
2. **Her boolean'dan sonra** hacim ve yüz sayısı değişti mi. Değişmediyse işlem ıskaladı.
3. **Hacim** beklenenle uyuşuyor (göreli fark en çok %1, basit prizmatik parçalarda fark 0.01 mm3 düzeyinde çıkar).
4. **Sınır kutusu** şartnamedeki dış ölçülerle uyuşuyor.
5. **Tek katı** ve **geçerli**: MCP'de `validate` PASS ve `n_solids` 1; Python'da `is_valid` True ve 1 katı.
6. **STEP dışa aktarıldı ve yeniden ölçüldü:** STEP dosyası `measure.py` ile (ya da MCP'de `import_cad_file` sonra
   `measure`) tekrar ölçülür. Teslim edilen dosya ölçülen dosyadır.
7. Önemli özellikler: delik çapı ve ekseni `measure` yüzey envanterinden (`"type": "Cylinder", "diameter": 8.0`).

Görüntü (`render_view`) yalnız sayılar tuttuktan sonra bakılır; kanıt değildir.

## Rapor biçimi

Ajan sonucu tabloyla verir, her satırda beklenen, ölçülen ve kaynak:

```
Parça: block_with_hole · build123d 0.13.0 · 2026-12-08
| Ölçü         | Beklenen         | Ölçülen          | Araç                  | Sonuç |
| Hacim        | 11497.35 mm3     | 11497.3452 mm3   | measure.py (STEP)     | geçti |
| Sınır kutusu | 40 x 30 x 10 mm  | 40.0 x 30.0 x 10.0 mm | measure.py (STEP) | geçti |
| Katı sayısı  | 1                | 1                | measure.py            | geçti |
| Geçerlilik   | True             | True             | is_valid / validate   | geçti |
Dosya: out/block_with_hole.step
```

Ölçülemeyen bir şey varsa satıra "ölçülmedi" yazılır, geçti sayılmaz.
