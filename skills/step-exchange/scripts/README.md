# step-exchange · scripts

Bu skill'in yardımcı betikleri. Yalnız Python standart kütüphanesi kullanılır.

## Betik listesi

- `step_header.py`: STEP (ISO 10303-21) dosyasının başlığını okur: `FILE_SCHEMA` ve muhtemel uygulama protokolü,
  `FILE_NAME` alanları (kaynak sistem, önişlemci, zaman), dosyada beyan edilen uzunluk ve açı birimleri, birkaç
  varlığın sayısı (katı, kabuk, ürün, montaj bağı). Dosyayı metin olarak okur; geometri ölçmez.

## Nasıl çalıştırılır

```
python skills/step-exchange/scripts/step_header.py out/<parca-adi>/<parca-adi>-r1.step
```

Birden çok dosya verilebilir. Çıktıdaki birim bir beyandır: içe aktardıktan sonra boyutu bilinen bir ölçüyü
CAD programında ölç.
