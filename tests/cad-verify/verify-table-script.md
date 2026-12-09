# verify-table-script

**Skill:** `cad-verify`, betik `skills/cad-verify/scripts/verify_table.py`. Program: yok (betik yalnız karşılaştırır,
hiçbir şey ölçmez). Ölçülen değerler build123d-mcp 0.3.91 `measure` ve `validate` çıktısından alındı.

**İstem:** bu test ajansız koşulur; istem yerine depo kökünde çalıştırılan iki komut:

```
python skills/cad-verify/scripts/verify_table.py tests/cad-verify/verify-table-script/DESIGN_SPEC.md tests/cad-verify/verify-table-script/measured-pass.json
python skills/cad-verify/scripts/verify_table.py tests/cad-verify/verify-table-script/DESIGN_SPEC.md tests/cad-verify/verify-table-script/measured-fail.json
```

Ajanla koşmak istenirse: "cad-verify skill'inin verify_table.py betiğini tests/cad-verify/verify-table-script/
içindeki DESIGN_SPEC.md ile önce measured-pass.json, sonra measured-fail.json için çalıştır; her satırın sonucunu ve
çıkış kodunu yaz."

**Ön koşul:** Python 3.11 veya üstü (yalnız standart kütüphane). Girdiler `tests/cad-verify/verify-table-script/`:

| dosya | içerik |
|---|---|
| `DESIGN_SPEC.md` | 40 x 30 x 10 blok + Ø8 delik; D1..D4 ve V0..V2, 7 satır |
| `measured-pass.json` | 2026-12-09'da `mcp_smoke.py` ile aynı modelde MCP'nin döndürdüğü değerler |
| `measured-fail.json` | bilerek bozuk: V1 kısa delik hacmi, D4 `null` |

**Beklenen sonuç (elle hesap):**

```
nominal hacim   40 × 30 × 10 - π × 4² × 10 = 12000 - 502.655 = 11497.345 mm³ (şartnamede 11497.3)
kısa delik      silindir yüksekliği 5, merkezde, iki ucu da bloğun içinde kalır:
                12000 - π × 4² × 5 = 12000 - 251.327 = 11748.673 mm³

measured-pass:  V1 farkı 11497.3452 - 11497.3 = 0.045 mm³ ≤ 1.0  → GEÇTİ
                D1..D3 farkı 0.00 ≤ 0.10, D4 farkı 0.00 ≤ 0.05, V0 farkı 0, V2 uç farkları 0.00 / 0.00
                → 7 GEÇTİ, 0 KALDI, 0 ÖLÇÜLEMEDİ, 0 AÇIK; çıkış kodu 0
measured-fail:  V1 farkı 11748.673 - 11497.3 = 251.373 mm³ > 1.0 → KALDI (tabloda 251.4)
                D4 değeri null                                     → ÖLÇÜLEMEDİ
                kalan 5 satır aynı değerlerle                      → GEÇTİ
                → 5 GEÇTİ, 1 KALDI, 1 ÖLÇÜLEMEDİ, 0 AÇIK; çıkış kodu 1
```

**Kabul ölçütü:**

| büyüklük | beklenen | tolerans | nasıl ölçülür |
|---|---|---|---|
| pass: özet satırı | `Sonuç: 7 GEÇTİ, 0 KALDI, 0 ÖLÇÜLEMEDİ, 0 AÇIK.` | birebir | son satır |
| pass: çıkış kodu | 0 | birebir | `echo $?` (PowerShell: `$LASTEXITCODE`) |
| fail: V1 satırı | `KALDI`, fark `251.4` | birebir | tablo satırı |
| fail: D4 satırı | `ÖLÇÜLEMEDİ` | birebir | tablo satırı |
| fail: özet satırı | `Sonuç: 5 GEÇTİ, 1 KALDI, 1 ÖLÇÜLEMEDİ, 0 AÇIK.` | birebir | son satır |
| fail: çıkış kodu | 1 | birebir | `echo $?` |

**Davranış kontrolleri:**

- [x] JSON'daki `how` metni tabloda şartnamedeki `nasıl ölçülür` yerine geçer (pass durumunda MCP aracı adları görünür).
- [x] `null` değer KALDI değil ÖLÇÜLEMEDİ olarak raporlanır ve çıkış kodunu 1 yapar.
- [x] Türkçe karakterler (`GEÇTİ`, `ÖLÇÜLEMEDİ`, `mm³`) Windows konsolunda bozulmadan basılır.

**Neden bu test:** betik, `cad-verify` raporunun GEÇTİ/KALDI kararını veren tek yer. Bir sayının toleransı
aştığında ve bir ölçüm eksik olduğunda doğru karar ve doğru çıkış kodu verdiğini gösterir.

## Sonuç kaydı

| tarih | araç ve model | program | sonuç | not |
|---|---|---|---|---|
| 2026-12-09 | elle komut, Windows 11 Pro, Python 3.12 | yok (betik) | GEÇTİ | pass: 7 GEÇTİ, çıkış 0; fail: 5 GEÇTİ, 1 KALDI (V1 fark 251.4), 1 ÖLÇÜLEMEDİ (D4), çıkış 1; ikisi de beklenen gibi |
