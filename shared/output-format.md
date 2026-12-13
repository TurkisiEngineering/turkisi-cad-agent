# Çıktı biçimi

Ajanların yazdığı raporların, tabloların ve dışa aktarılan dosyaların ortak biçimi. Bir rol bir sonrakine
yalnız bu dosyalarla iş devreder; sohbet geçmişine güvenilmez.

## İş klasörü

Her parça için bir iş klasörü açılır. Varsayılan yer `out/<parca-adi>/` (git dışında, `.gitignore` içinde).
Kullanıcı başka bir yer verirse o kullanılır. Adlandırma: [naming.md](naming.md).

```
out/<parca-adi>/
  REQUEST.md                  özgün istek ve kapsam
  WORKFLOW.json               tools/workflow.py tarafından tutulan devirler ve dosya özetleri
  DESIGN_SPEC.md              şartname (design-spec, spec-writer)
  MODEL_LOG.md                model notları, revizyon geçmişi (cad-modeler)
  measured-r<n>.json          ölçülen değerler, makine okur (cad-verify)
  VERIFY_R<n>.md              ölçüm tablosu, her revizyon için (cad-verify, verifier)
  rechecked-r<n>.json         bağımsız inceleyicinin ham ölçümleri
  REVIEW_R<tur>.md            APPROVED / REVISE kararı, her tur için (design-review)
  OUTPUT_REVIEW_R<n>.md       teslim dosyalarının bağımsız incelemesi
  DFM_REVIEW.md               üretilebilirlik raporu (dfm-review)
  EXCHANGE_R<n>.md            STEP aktarımı öncesi / sonrası ölçüm (step-exchange)
  DRAWING_CHECK.md            teknik resim kontrol tablosu (technical-drawing)
  VIEWS.md                    görsel listesi (render-views)
  RE_INTAKE.md, PARAM_TABLE.md, DEVIATION_R<n>.md   tersine mühendislik (reverse-engineering)
  girdi/                      kullanıcıdan gelen dosyalar (tarama, STEP, foto), değiştirilmez
  <parca-adi>-r<n>.<uzantı>   programın kendi model dosyası
  <parca-adi>-r<n>.step       STEP
  views/                      PNG görseller
```

`<n>` model revizyonudur. `<tur>` kaydedilmiş tasarım incelemelerini sayar. Bir doğrulama hatası
modeli r2'ye taşısa da ilk inceleme hâlâ tur 1 olabilir. Eski revizyon dosyalarını koru.
[İş akışı](workflow.md) her adımın kanıtını ve teslim koşullarını tanımlar.

## Rapor başlığı

Karar veya sapma raporunda ilk satırı sonuca ayır. Hemen altında, diğer raporlarda ise başta bu başlığı kullan.

```
# <RAPOR ADI> · <parca-adi> · r<n>

- Program: <program adı> (program kartı durumu: stub | draft | reviewed)
- Model: <model dosyası>
- Şartname: DESIGN_SPEC.md (tarih ya da revizyon)
- Tarih: YYYY-MM-DD
- Hazırlayan: <rol ya da skill adı>
```

## Sayı yazımı

- Ondalık ayırıcı nokta: `80.00`. Binlik ayırıcı kullanılmaz: `62832.0`.
- Uzunluk ve açı 2 ondalıkla, hacim ve alan 1 ondalıkla yazılır; program daha az hassasiyet veriyorsa olduğu gibi.
- Karşılaştırma yuvarlanmamış değerle yapılır, yazarken yuvarlanır. `measure` ve `step` için
  ham ölçümler tablonun kendisinde saklanır. Bu iki tabloda ölçülen değerleri yuvarlama.
- Birim tablo sütununda bir kez yazılır, hücrelerde tekrar edilmez.

## Ölçüm tablosu

`cad-verify` ve `design-review` bu tabloyu kullanır. Satırlar şartnamenin boyut tablosundaki kimliklerle eşleşir.

```
| id | özellik | nominal | tolerans | ölçülen | fark | birim | sonuç | nasıl ölçüldü |
|---|---|---|---|---|---|---|---|---|
| V0 | katı sayısı | 1 | 0 | 1 | 0 | adet | GEÇTİ | katı sorgusu |
| V1 | hacim | 62832.0 | ±0.5% | 62831.9 | -0.1 | mm³ | GEÇTİ | hacim aracı |
| D1 | dış genişlik X | 80.00 | ±0.10 | 80.00 | 0.00 | mm | GEÇTİ | sınır kutusu xmax-xmin |
| D4 | delik çapı | 6.60 | +0.10/0 | ÖLÇÜLEMEDİ | | mm | ÖLÇÜLEMEDİ | silindir yüzü seçilemedi |
```

- `fark` = ölçülen eksi nominal.
- `sonuç` yalnız şu dört değerden biridir:
  - `GEÇTİ`: fark tolerans içinde.
  - `KALDI`: fark tolerans dışında.
  - `ÖLÇÜLEMEDİ`: değer ölçülemedi, neden "nasıl ölçüldü" sütununda.
  - `AÇIK`: şartnamede tolerans yok; ölçülen değer yazılır, karar verilmez.
- Tablonun altında özet satırı: `Sonuç: 7 GEÇTİ, 1 KALDI, 0 ÖLÇÜLEMEDİ, 0 AÇIK.`
- Tablo `skills/cad-verify/scripts/verify_table.py` ile üretilebilir (fark ve sonuç hesabında hata olmasın diye).

## İnceleme kararı

`design-review` raporunun ilk satırı karardır. Onayda her gereksinime ait `## R1` benzeri bölümler
ve `## Karşı test` gerekir. Gerekliyse `## Ölçüm farkı` bölümünü ekle. Ayrıntılar
[design-review](../skills/design-review/SKILL.md) içindedir.

```
KARAR: APPROVED
```
ya da
```
KARAR: REVISE (tur 2 / 3)
```

Bulgular tablosu:

```
| id | önem | bulgu | kanıt (ölçülen) | düzeltme |
|---|---|---|---|---|
| RV2-01 | kritik | D4 delik konumu kaymış | delik ekseni X=31.50, şartname 30.00 ± 0.10 | delik merkezini X=30.00'a taşı |
```

Önem değerleri: `kritik` (şartnameyi bozar, APPROVED engeller), `büyük` (işlevi ya da üretimi riske atar,
APPROVED engeller), `küçük` (düzeltilmesi iyi olur, APPROVED engellemez). Kimlik: `RV<tur>-<sıra>`.

Teslim dosyaları için `OUTPUT_REVIEW_R<n>.md` ilk satırında `KARAR: APPROVED` veya `KARAR: REVISE`
bulunur. Her istenen çıktı için kodunu taşıyan bir başlık ve kontrol kanıtı yaz
(`## measure`, `## dfm`, `## step`, `## drawing`, `## views`).

## DFM raporu

```
| id | kart | kural (kartın satırı) | ölçülen | kart değeri | sonuç | düzeltme |
|---|---|---|---|---|---|---|
| DFM-01 | fdm-dfm | en ince et | 0.80 mm | (kartta stub) | KAYNAK YOK | kart doldurulunca yeniden bak |
```

`sonuç`: `UYGUN`, `UYGUN DEĞİL`, `ÖLÇÜLEMEDİ`, `KAYNAK YOK` (kart stub ya da sayı kartta yok).

## Dosya çıktıları

| Dosya | Ad | Not |
|---|---|---|
| model | `<parca-adi>-r<n>.<programın uzantısı>` | programın kendi biçimi |
| STEP | `<parca-adi>-r<n>.step` | AP sürümü raporda yazılır (`step-exchange`) |
| STL | `<parca-adi>-r<n>.stl` | yalnız baskı ya da görsel için; ölçü kaynağı değildir |
| görsel | `views/<parca-adi>-r<n>-<görünüş>.png` | görünüş: `on`, `ust`, `sag`, `izo`, `kesit-<eksen><değer>` |
| teknik resim | `<parca-adi>-r<n>-drawing.pdf` | |

Kullanıcıya verilen son mesaj, üretilen dosyaların yollarını ve özet satırlarını içerir; tablonun kendisi dosyadadır.
