# SolidCraft · doğrulama

> Durum: draft. Araçlar bu makinede SolidCraft 0.53.0 ile denendi (8 Aralık 2026).

Amaç: SolidCraft modelinde ölçüm yapmanın ve sonucu raporlamanın yolunu tarif etmek.

## Ölçüm araçları

| Araç | Ne verir | Not |
|---|---|---|
| `measure {}` | her gövde için `volume_mm3`, `area_mm2`, `bbox` (min, max), `center_of_mass`, `faces`, `edges`, `closed`, `mass_g` | denendi; gövde başına yaklaşık 0.9 KB (kaynak) |
| `measure {"summary":true}` | ad, hacim, sınır kutusu, yüz sayısı, `closed` | denendi; aşama kontrolü için yeter |
| `body_topology {"body":"Block","faces":"cylinders"}` | her silindir için `radius`, `axis`, `origin`, `extent`, yüz adları | denendi; delik ve pim konumu buradan |
| `inspect_design {"measure":false,"sketches":false}` | parametreler, zaman çizelgesi, her özelliğin `error` ve `warning` alanı | denendi (boş tasarımda) |
| `solidcraft-cli eval betik.json` | `measure` çıktısı ve parametreler, dosya yazmaz | denendi |
| `solidcraft-cli eval parca.sc --param D=10` | kayıtlı tasarım başka değerde | denendi |
| `solidcraft-cli snapshot betik.json --out a.png --view iso` | başsız PNG | denendi, yaklaşık 1 s |

Tam `body_topology` (filtre olmadan) 25 ile 45 KB tutar; son çare (kaynak: modeling skill).

## Zorunlu kontroller

Her aşamadan sonra, "tamam" demeden önce:

1. **Önce sayı.** Kurmadan önce beklenen hacmi, sınır kutusunu ve yüz sayısını elle hesapla.
2. **Hacim.** `measure` ile karşılaştır. Kaynağa göre analitik ve ölçülen hacim %0.001 ile %0.01 arasında tutar;
   bu makinede blok için fark 0 çıktı (11497.345175 mm³ ölçülen, 12000 - 160π hesaplanan). Değişmeyen hacim =
   ıskalayan kesim.
3. **Sınır kutusu.** `bbox.max - bbox.min` şartnamedeki dış ölçülerle aynı mı.
4. **Gövde sayısı ve `closed: true`.** Fazladan gövde, birleşmeyen bir özellik demektir.
5. **Konumlar.** Delik ve pimler `body_topology` silindirlerinden: `radius`, `axis`, `origin`'in x, y değerleri
   (Z için `origin_z + extent`, bkz. [known-traps.md](known-traps.md) T14).
6. **Zaman çizelgesi temiz.** `inspect_design` içinde hiçbir özellikte `error` yok; `warning` varsa hacmi yeniden kontrol et.
7. **Parametre testi.** Bir sürüş parametresini değiştir, ölç, geri al. Bu makinede: blok `D=10` ile 11214.6 mm³
   (12000 - 250π), plaka `L=120` ile 35335.2 mm³ (kaynak değeriyle aynı).
8. **Son bakış.** Bir izometrik görüntü (`snapshot` ya da MCP `screenshot {"source":"model","view":"iso"}`);
   iç özellikler için `top`.

## Rapor biçimi

Hub'ın ölçüm tablosu kullanılır (`shared/output-format.md`), "nasıl ölçüldü" sütununa SolidCraft aracı yazılır:

```
| id | özellik | nominal | tolerans | ölçülen | fark | birim | sonuç | nasıl ölçüldü |
|---|---|---|---|---|---|---|---|---|
| V1 | hacim | 11497.3 | ±0.01% | 11497.3 | 0.0 | mm³ | GEÇTİ | measure volume_mm3 |
| D1 | dış genişlik X | 40.00 | ±0.01 | 40.00 | 0.00 | mm | GEÇTİ | measure bbox max-min |
| D2 | delik çapı | 8.00 | ±0.01 | 8.00 | 0.00 | mm | GEÇTİ | body_topology radius x 2 |
```

Raporun başına SolidCraft sürümünü yaz (MCP'de `version` aracı, komut satırında `solidcraft-cli --version`).
