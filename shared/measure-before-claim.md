# Ölçmeden konuşmayız

Ajan, CAD programında ölçmediği hiçbir boyutu, hacmi, kütleyi, boşluğu ya da "geçti" sonucunu söylemez.
Ölçemiyorsa bunu açıkça yazar. Bu kural bütün skill'lerin ve ajanların üstündedir.

## İlke

1. Her sayı bir ölçümden gelir: CAD programının ölçüm aracının bu oturumda, **modelin şu anki revizyonu**
   üzerinde döndürdüğü değer, ya da bu değerlerden yapılmış ve gösterilmiş bir hesap.
2. Model değiştiyse eski ölçümler geçersizdir. Her değişiklikten sonra etkilenen satırlar yeniden ölçülür.
3. Ölçülmeyen değer "ölçüldü" diye yazılmaz, tahmin "sonuç" diye yazılmaz.
4. Ölçülemeyen değer `ÖLÇÜLEMEDİ` diye işaretlenir, nedeni yazılır ve o satır geçmiş sayılmaz.

## Ölçüm sayılan ve sayılmayan

| Ölçüm sayılır | Ölçüm sayılmaz |
|---|---|
| programın hacim, sınır kutusu, alan, mesafe, açı aracının döndürdüğü değer | betikte ya da şartnamede yazan parametre değeri ("80 yazdım, 80'dir") |
| programın topoloji sorgusundan okunan silindir ekseni ve yarıçapı | işlemin "başarılı" ya da `ok: true` dönmesi |
| ölçülen değerlerden yapılmış, raporda gösterilmiş hesap (ör. hacim × yoğunluk) | ekran görüntüsüne ya da render'a bakıp verilen karar |
| içe aktarılmış dosyada aynı yolla yapılan yeniden ölçüm | önceki revizyonda yapılmış ölçüm |
| | başka bir ajanın raporundaki sayı (bağımsız incelemede yeniden ölçülür) |

Görsel (kesit, render) bir şeyin **yanlış olduğunu** göstermek için yeterlidir; **doğru olduğunu** kanıtlamak
için yeterli değildir. Doğruluk sayıyla kanıtlanır.

## Ne ölçülür

Her model için en az şunlar (ayrıntı `skills/cad-verify/SKILL.md`):

- katı sayısı ve geçerlilik (geçerli, kapalı tek katı mı)
- hacim
- sınır kutusu (xmin..xmax, ymin..ymax, zmin..zmax)
- şartnamenin boyut tablosundaki her satır (delik çapı ve konumu, et kalınlığı, açı ...)

Bir işlemin işe yarayıp yaramadığı hacim farkıyla kontrol edilir: delik açtıktan sonra hacim azalmadıysa delik
modele girmemiştir; birleştirmeden sonra katı sayısı arttıysa parçalar birbirine değmemiştir.

## İzin verilen ve yasak cümleler

| Yasak | Yerine |
|---|---|
| "Parça hazır, bütün ölçüler doğru." | "D1..D8 ölçüldü, 8/8 GEÇTİ (tablo `VERIFY_R2.md`)." |
| "Delik 6.6 mm." (betikte öyle yazdığı için) | "D4 delik çapı: ölçülen 6.600 mm (silindir yarıçapı 3.300 × 2)." |
| "Hacim yaklaşık 60 cm³ olmalı." (sonuç gibi) | "Beklenen hacim 62 832 mm³ (elle hesap, şartname §4); ölçülen 62 831.9 mm³." |
| "Et kalınlığı yeterli." | "En ince et ölçülen 1.82 mm (kesit Y=0); şartname 2.0 ± 0.1 mm, KALDI." |
| "Montaj çakışmasız." | "Çakışma hacmi ölçülen 0.0 mm³ (6 çiftin hepsi)." ya da "Çakışma ölçülemedi: program bu sorguyu sunmuyor." |
| "STEP doğru aktarıldı." | "STEP içe aktarıldı, hacim farkı 0.02 mm³, sınır kutusu aynı (tablo)." |
| "Kalıptan çıkar." | "Çıkma açısı kontrolü yapılmadı: ilgili kart stub, sayı kaynağı yok." |

## Ölçüm nasıl raporlanır

- Her değer: büyüklük, ölçülen sayı, birim, nasıl ölçüldüğü. Biçim: [output-format.md](output-format.md).
- Sayı programın döndürdüğü hassasiyetten yuvarlanarak yazılır, yuvarlama karşılaştırmadan **sonra** yapılır.
- Raporun başında modelin revizyonu ve dosyası yazılır: ölçüm hangi modele ait, belli olsun.

## Ölçülemeyen durumlar

Bir değer ölçülemiyorsa (program o sorguyu sunmuyor, MCP sunucusu stub, model açılmıyor, özellik seçilemiyor):

1. Satırı `ÖLÇÜLEMEDİ` yaz, nedenini bir cümleyle yaz.
2. Ölçmenin başka bir yolunu dene: kesit alıp kesitte ölçmek, iki yüz arası mesafe, STEP'e aktarıp başka bir
   araçta ölçmek. Denediğini yaz.
3. Yine olmuyorsa kullanıcıya söyle ve ne gerektiğini yaz (ör. "programın verify.md dosyası stub, ölçüm aracı
   tanımlı değil").
4. `ÖLÇÜLEMEDİ` satırı olan model taslak kalır. Kullanıcı bu eksikle teslim isterse kapsamı ve
   kullanıcı kabulünü rapora yaz. Bu kabul bağımsız tasarım onayı sağlamaz.
