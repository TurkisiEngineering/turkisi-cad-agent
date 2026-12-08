# cad-verify · scripts

Bu skill'in yardımcı betikleri. Yalnız Python standart kütüphanesi kullanılır.

## Betik listesi

- `verify_table.py`: `DESIGN_SPEC.md` içindeki D ve V tablolarını ve ölçülen değerleri (`measured-r<n>.json`)
  okur, `shared/output-format.md` biçiminde ölçüm tablosunu yazar: fark, tolerans kararı, özet satırı.
  Betik hiçbir şey ölçmez; yalnız karşılaştırır. Ölçülen değerler programın ölçüm aracından gelir.

## Nasıl çalıştırılır

```
python skills/cad-verify/scripts/verify_table.py out/<parca-adi>/DESIGN_SPEC.md out/<parca-adi>/measured-r1.json
```

Tablo ekrana yazılır; `--out <dosya>` verilirse ayrıca dosyaya da yazılır.

`measured-r1.json` örneği:

```
{
  "V0": 1,
  "V1": {"value": 38631.2, "how": "hacim aracı"},
  "V2": [-40.0, 40.0],
  "D1": 80.0,
  "D3": {"value": null, "how": "silindir yüzü seçilemedi, kesitle de denendi"}
}
```

Çıkış kodu: bütün satırlar `GEÇTİ` ise 0, değilse 1, girdi hatasında 2.
