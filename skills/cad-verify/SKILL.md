---
name: cad-verify
description: Measure geometry against DESIGN_SPEC.md and write a revision-specific verification report with raw measurements. Use after CAD edits, STEP import, before independent design review and for standalone measurement requests (ölçüm, doğrulama, kontrol, tolerans).
status: draft
---

# cad-verify

Amaç: Modeli şartnameye göre ölçmek ve yalnız ölçülmüş değerleri raporlamak. Ana ilke:
`shared/measure-before-claim.md`.

## Ne zaman kullanılır

- Her modelleme adımından sonra (bir özellik eklendi, bir ölçü değişti).
- Bir revizyon bittiğinde, `design-review` öncesinde.
- Bir STEP içe aktarıldıktan sonra (`step-exchange`).
- Kullanıcı "doğru mu", "ölç", "tolerans içinde mi" dediğinde.

## Girdi

- `out/<parca-adi>/DESIGN_SPEC.md`: D tablosu (boyutlar) ve V tablosu (katı sayısı, hacim, sınır kutusu).
- Modelin şu anki revizyonu (programın dosyası ya da açık oturum) ve revizyon numarası `r<n>`.
- Programın ölçüm yolu: `programs/<program>/verify.md` ve `skills/cad-<program>/SKILL.md`.
- Tablo biçimi: `shared/output-format.md`. Ölçüm yöntemleri: `skills/cad-verify/references/measurement-methods.md`.

Salt ölçüm talebinde `existing` rotasının `measure` aşamasını kullan. Yalnız istenen özellikleri ölç.
`VERIFY_R<n>.md` tablosunda ham değerleri tam hassasiyetle sakla. Kabul ölçütü yoksa nominal ve
tolerans hücrelerini boş bırak, `AÇIK` yaz. Raporu bağımsız çıktı incelemesine ver.
Tasarımın doğrulanması isteniyorsa önce `design-spec` ile ölçütleri netleştir.

## Adımlar

1. **Programın ölçüm yolunu oku.** `programs/<program>/verify.md`. Dosya stub ise kullanıcıya söyle ve programın
   skill'indeki ölçüm araçlarıyla devam et; hangi aracı kullandığını rapora yaz.
2. **Revizyonu sabitle.** Hangi dosyanın, hangi revizyonun ölçüldüğünü not et. Ölçüm sırasında model değişirse
   baştan başla.
3. **Önce temel kontroller (V satırları).** Sırayla:
   1. Geçerlilik ve katı sayısı: model geçerli mi, kaç katı var. Beklenen 1 iken 2 çıkarsa bir gövde
      değmeden eklenmiştir; 0 çıkarsa model katı değil (yüzey ya da açık kabuk).
   2. Hacim. Beklenenden büyük fark bir özelliğin eksik ya da fazla olduğunu gösterir. Fark varsa diğer satırlara
      geçmeden önce hangi özelliğin sorumlu olduğunu bul (özellik özellik hacim farkına bak).
   3. Sınır kutusu: xmin..xmax, ymin..ymax, zmin..zmax. Orijin ve eksen hatası en kolay burada görünür.
4. **D satırlarını ölç.** Her satırı şartnamenin `nasıl ölçülür` sütunundaki yöntemle, programın skill'ine göre ölç:
   - Delik çapı ve konumu: silindirik yüzün yarıçapı ve ekseni topoloji sorgusundan. Ağırlık merkezinden ya da
     hacimden konum çıkarılmaz (simetrik parçada ağırlık merkezi delik kaysa da değişmeyebilir).
   - Et kalınlığı: kesit alıp kesitte iki kenar arası mesafe, ya da iki paralel yüz arası mesafe.
   - Açı: iki yüzün normalleri ya da iki kenar arası açı.
   - Adet (delik sayısı, nervür sayısı): topolojiden sayılır, görselden değil.
   Her ölçümü programın döndürdüğü hassasiyetle `measured-r<n>.json` dosyasına yaz.
   Her kimliğin değeri `{"value": 8.003, "how": "silindir yarıçapı × 2"}` biçimindedir.
   V2, V3 ve V4 için `value` iki uçlu dizidir. V5 için geçerli tüm katıları 1, geçersizliği 0 ile bildir.
   Bağımsız inceleyici aynı şemayı `rechecked-r<n>.json` dosyasında kullanır.
5. **Ölçülemeyen satır.** Ölçemiyorsan uydurma: `{"value": null, "how": "neden"}` yaz. Önce başka bir yol dene
   (kesit, iki yüz mesafesi, STEP'e aktarıp yeniden ölç), denediğini nedenin içine yaz.
6. **Tabloyu üret.** Fark ve sonucu elle hesaplama, betiği çalıştır:
   `python skills/cad-verify/scripts/verify_table.py out/<parca-adi>/DESIGN_SPEC.md out/<parca-adi>/measured-r<n>.json`
   Betik tabloyu ekrana yazar. Tabloyu rapora olduğu gibi koy. Python yoksa yalnız taslak rapor ver.
7. **Raporu yaz.** `out/<parca-adi>/VERIFY_R<n>.md`: rapor başlığı (`shared/output-format.md`), ölçüm tablosu,
   özet satırı, ölçüm sırasında görülen başka sorunlar (ör. beklenmeyen ikinci katı), kullanılan araçlar.
8. **Sonucu bildir.** Kullanıcıya ya da bir sonraki role yalnız özet satırı ve `KALDI` / `ÖLÇÜLEMEDİ` satırlarının
   kimlikleri; tablo dosyadadır.

## Tolerans ve yuvarlama kuralları

- `fark = ölçülen - nominal`. Karar yuvarlanmamış farkla verilir, rapora yuvarlanmış değer yazılır
  (uzunluk ve açı 2 ondalık, hacim ve alan 1 ondalık).
- Simetrik tolerans `±t`: `-t <= fark <= +t` ise `GEÇTİ`. Asimetrik `+a/-b`: `-b <= fark <= +a`.
  Yüzde tolerans nominalin yüzdesidir.
- Aralık satırı (`a..b`, sınır kutusu): iki uç ayrı karşılaştırılır, ikisi de içindeyse `GEÇTİ`.
- Şartnamede tolerans `belirtilmedi` ise sonuç `AÇIK`: ölçülen değer yazılır, karar verilmez. `AÇIK` satır
  `GEÇTİ` sayılmaz; şartnamenin Q sorusu cevaplanınca yeniden değerlendirilir.
- Toleransı sen koymazsın, genişletmezsin. Tolerans kaynağı şartnamedir.
- Ölçüm aracının kendi hassasiyeti toleransa yakınsa (ör. tessellation üzerinden ölçüm) bunu rapora yaz.

## Doğrulama

Rapor tamam sayılmadan önce:

- [ ] Şartnamedeki her D ve V satırı tabloda var (eksik satır = `ÖLÇÜLEMEDİ`, "ölçüm girilmedi").
- [ ] Her ölçülen değerin "nasıl ölçüldü" sütunu dolu.
- [ ] Tablodaki hiçbir sayı betik parametresinden ya da önceki revizyondan kopyalanmadı.
- [ ] Revizyon numarası ve model dosyası başlıkta.
- [ ] Özet satırı tablo ile tutarlı.

Koordinatör `shared/workflow.md` uyarınca devri kaydeder. Tüm satırlar `GEÇTİ` ise bağımsız
tasarım incelemesi başlar. `KALDI` durumunda yeni revizyonda ölçümleri yinele.
`ÖLÇÜLEMEDİ` ve `AÇIK` onayı engeller. Mevcut modelde salt ölçüm istenmişse ölçüm tablosunu
`output-reviewer` kontrol eder. Şartnamesiz raporda uygunluk kararı verme.

## Tuzaklar

- İşlemin `ok`, `success` dönmesini sonuç saymak. Delik açıldıktan sonra hacim azalmadıysa delik yoktur.
- Hacim doğru diye her şeyi doğru saymak: aynı hacimle yanlış yerde bir delik olabilir. Konumlar ayrıca ölçülür.
- Sınır kutusunu tessellation'dan almak: bazı araçlar yaklaşık kutu döndürür, eğri yüzlerde fark çıkar. Programın
  verify.md dosyası hangisinin kesin olduğunu söyler.
- Birim karışıklığı (cm, m, inç): ilk ölçümde boyutu bilinen bir değeri kontrol et (`shared/units-and-axes.md`).
- Modelin yeniden oluşturulmadan ölçülmesi: parametre değiştikten sonra modelin güncellendiğinden emin ol.
- Desen ya da ayna ile çoğaltılmış özelliklerde yalnız ilk örneği ölçmek. Her örneğin konumu ölçülür.

## İlgili bilgi kartları

Ölçüm için kart gerekmez. Tolerans kaynağı şartnamedir; şartname bir karttan tolerans aldıysa (ör.
`general-tolerances-iso-2768`, `iso-286-fits`) kart kimliği şartnamede yazılıdır. Kart stub ise o tolerans
şartnamede `belirtilmedi` kalır.
