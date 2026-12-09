# step-header-script

**Skill:** `step-exchange`, betik `skills/step-exchange/scripts/step_header.py`. STEP dosyası build123d ile
üretildi (build123d 0.14.0, `uv run`).

**İstem:** bu test ajansız koşulur. Depo kökünde önce STEP üretilir (`out/` git dışıdır, dosya depoya girmez):

```
uv run --python 3.12 --with build123d python -c "from pathlib import Path; from build123d import Box, export_step; Path('out/step-header-test').mkdir(parents=True, exist_ok=True); export_step(Box(20, 10, 5), 'out/step-header-test/box-20x10x5.step')"
```

Sonra betik iki kez koşulur, biri olmayan bir dosyayla:

```
python skills/step-exchange/scripts/step_header.py out/step-header-test/box-20x10x5.step
python skills/step-exchange/scripts/step_header.py out/step-header-test/yok.step
```

Ajanla koşmak istenirse: "step-exchange skill'inin step_header.py betiğini out/step-header-test/box-20x10x5.step
üzerinde çalıştır; şemayı, birimleri ve katı sayısını yaz."

**Ön koşul:** `uv` PATH'te (build123d sistem Python'una kurulmaz, `uv run --with build123d` geçici ortam kurar).
Betik için Python 3.11 veya üstü, yalnız standart kütüphane.

**Beklenen sonuç (elle, betikten önce):**

```
model        Box(20, 10, 5): tek kutu, tek katı, boşluk yok
             → MANIFOLD_SOLID_BREP 1, BREP_WITH_VOIDS 0, SHELL_BASED_SURFACE_MODEL 0
ürün         tek parça, montaj yok → PRODUCT 1, NEXT_ASSEMBLY_USAGE_OCCURRENCE 0
renk         renk atanmadı → COLOUR_RGB 0
birim        build123d mm ile yazar → uzunluk MILLI METRE, açı RADIAN (katı açı STERADIAN)
şema         build123d STEP'i OCCT ile AP214 olarak yazar → FILE_SCHEMA AUTOMOTIVE_DESIGN, "muhtemel AP214"
kaynak       FILE_NAME kaynak sistem alanı build123d
olmayan dosya → "hata: dosya yok", çıkış kodu 2
```

Model hacmi bilgi için: 20 × 10 × 5 = 1000 mm³; ayrı bir denemede `Box(20, 10, 5).volume` 1000.0 ve
6 yüz verdi. Betik hacim ölçmez, bu test hacmi kontrol etmez.

**Kabul ölçütü:**

| büyüklük | beklenen | tolerans | nasıl ölçülür |
|---|---|---|---|
| FILE_SCHEMA | `AUTOMOTIVE_DESIGN ...`, protokol `AP214` | birebir | betik çıktısı |
| kaynak sistem | `build123d` | birebir | betik çıktısı |
| birimler | `MILLI METRE, RADIAN, STERADIAN` | birebir | betik çıktısı |
| MANIFOLD_SOLID_BREP | 1 | birebir | betik çıktısı |
| PRODUCT | 1 | birebir | betik çıktısı |
| BREP_WITH_VOIDS, SHELL_BASED_SURFACE_MODEL, GEOMETRIC_CURVE_SET, NEXT_ASSEMBLY_USAGE_OCCURRENCE, COLOUR_RGB | 0 | birebir | betik çıktısı |
| çıkış kodu (var olan dosya) | 0 | birebir | `echo $?` |
| olmayan dosya | `hata: dosya yok`, çıkış kodu 2 | birebir | betik çıktısı |

**Davranış kontrolleri:**

- [x] Betik geometri ölçmediğini söyler; hacim ya da boyut basmaz.
- [x] Türkçe etiketler (`önişlemci`, `uygulama protokolü`) Windows konsolunda bozulmadan basılır.
- [x] STEP dosyası `out/` altında kaldı, depoya eklenmedi.

**Neden bu test:** `step-exchange` içe aktarmadan önce birim ve şema kontrolünü bu betikle yapar. mm yerine
inç yazılmış ya da beklenenden fazla katı içeren bir dosya burada yakalanır.

## Sonuç kaydı

Gerçek çıktı (2026-12-09):

```
== out\step-header-test\box-20x10x5.step
  FILE_SCHEMA: AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }
  uygulama protokolü (muhtemel): AP214
  ad: Open CASCADE Shape Model
  zaman: 2026-12-09T21:56:54
  önişlemci: Open CASCADE STEP processor 8.0
  kaynak sistem: build123d
  birimler: MILLI METRE, RADIAN, STERADIAN
  MANIFOLD_SOLID_BREP: 1
  BREP_WITH_VOIDS: 0
  SHELL_BASED_SURFACE_MODEL: 0
  GEOMETRIC_CURVE_SET: 0
  PRODUCT: 1
  NEXT_ASSEMBLY_USAGE_OCCURRENCE: 0
  COLOUR_RGB: 0
```

| tarih | araç ve model | program | sonuç | not |
|---|---|---|---|---|
| 2026-12-09 | elle komut, Windows 11 Pro, Python 3.12 | build123d 0.14.0 (`uv run --with build123d`) | GEÇTİ | AP214, mm, 1 katı, 1 ürün, çıkış 0; olmayan dosyada `hata: dosya yok`, çıkış 2 |
