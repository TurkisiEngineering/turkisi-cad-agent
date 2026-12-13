---
name: design-review
description: Independently review a verified CAD revision against the original request and spec, remeasure geometry and challenge plausible defects. Use for all design approvals including edits and reconstructions. Return APPROVED or REVISE with evidence and follow-up tests.
status: draft
---

# design-review

İnceleyici, özgün isteğin karşılandığını ve önceki aşamaların hangi hatayı kaçırabileceğini denetler.
`shared/workflow.md` içindeki `review` aşamasında çalışır. Teslim dosyalarının kontrolü `output-reviewer` rolündedir.

## 1. Bağımsız incelemeyi başlat

Koordinatör `verify` devrini kaydetmiş olmalı. Modeli, şartnameyi, kaynak analizini veya doğrulama
raporunu sen hazırladıysan görevi devret. İş klasöründeki `WORKFLOW.json` dosyasından güncel modelin
revizyonunu ve inceleme turunu al. Dosya adındaki `n` revizyonu, `tur` inceleme sayısını gösterir.

Önce `REQUEST.md`, özgün girdiler, `DESIGN_SPEC.md` ve sabit model kopyasını aç.
Şartnamenin atladığı, yanlış yorumladığı veya fazladan getirdiği bir koşul var mı bak.
Her gereksinimi ilgili özelliğe ve kabul ölçütüne bağla. Birim, orijin, simetri, el yönü ve
toleransın dayanağını denetle. Gerekirse `knowledge/INDEX.md` üzerinden yalnız ilgili kartı aç,
"Sayılar" satırının kapsamını ve birimini kontrol et. Kritik bilgi eksikse belirsizliği kaydet.

## 2. Kendi kanıtını üret

1. Seçilen programın `verify.md` dosyasını ve ölçüm araçlarını kullan. Modeli temiz belgede yeniden aç.
   Kaynak kodu dışarıdan geldiyse `shared/security.md` kurallarını uygula. Kaydedilmiş modeli değiştirme.
2. `cad-verify` ile tüm D ve V satırlarını ölç. Yöntemini ve ham değerleri `rechecked-r<n>.json`
   dosyasına yaz. Kritik özellikleri mümkünse farklı referanstan sına. Bir deliğin çapı için silindir
   yüzünü, konumu için bir referans yüzüne mesafeyi veya kesitteki merkezi kullan.
3. Bir **karşı test** seç. Şartname tablosu geçse bile hangi hata işlevi bozabilir? Bunun için yeni bir
   kontrol yap. Delik eksenini aynalamak hacmi koruyabilir. Boydan boya delik yerine kör delik,
   birbiriyle birleşmeyen çıkıntılar veya çakışan montaj parçaları için ilgili kesiti ve yüzleri incele.
   Hatanın varlığını nasıl ayırt edeceğini, hangi özelliği sınadığını ve bulduğun kanıtı yaz.
4. `render-views` yönleriyle izometrik görünüşü ve X, Y, Z eksenlerine dik kesitleri kaydet.
   Kesitleri kritik detaylardan geçir. Görseldeki şüpheyi CAD'de ölç. İstenen parametrik davranışı bir
   çalışma kopyasında dene. Bir parametre değiştiğinde ilgili ölçüleri ve komşu özellikleri tekrar kontrol et.
5. `reverse` işinde `reverse-engineering` bölüm 5 ile özgün kaynağa dön. Ölçek ve hizalamayı doğrula,
   saklı referansları veya çift yönlü sapmayı ölç ve `DEVIATION_R<n>.md` yaz.
6. Bağımsız ölçümü kaydettikten sonra `VERIFY_R<n>.md`, `measured-r<n>.json`, varsa `MODEL_LOG.md`
   ve önceki incelemelerle karşılaştır. İki ölçüm farklıysa aynı özelliği yeniden seç, yöntemi ve birimi
   sınayıp nedeni belirle. Tolerans içindeki sayısal farkları da yöntem ve ölçüm hassasiyetiyle açıkla.
   Açıklanamayan fark kritik bulgudur. Eski bulguları yeniden test et.

## 3. Karar ve düzeltme

`REVIEW_R<tur>.md` ilk satırını karara ayır. Sonra
`shared/output-format.md` içindeki rapor başlığını, yeniden ölçüm tablosunu ve görünüş yollarını yaz.
Her R kimliği için ayrı bir `## R1`, `## R2` başlığı altında kontrolü ve kanıtı göster.
`## Karşı test` bölümüne bağımsız deneyi yaz. Ölçümler farklıysa `## Ölçüm farkı` altında her
ilgili D/V kimliğini, iki ölçümü, yöntemi ve çözümü kaydet.

- `KARAR: APPROVED` için özgün isteğin tüm koşulları karşılanmalı. Her D/V satırı iki ölçümde de
  `GEÇTİ` olmalı. Kritik ve büyük bulgular kapanmış olmalı. `reverse` için ayrıca `SAPMA: UYGUN` gerekir.
  Önceki her bulgu için `RV1-01 kapandı` biçiminde kimlik ve kapanış kanıtını yaz.
  Açık küçük önerileri bulgu tablosundan ayrı tut.
- Aksi durumda `KARAR: REVISE (tur <tur> / 3)` yaz. Her bulguda `RV<tur>-<sıra>`, önem, ilgili
  R/D/V kimliği, özellik ve konum, beklenen, ölçülen ve yöntem, düzeltme sorumlusu ve tekrar testi bulunur.
  Kaynaksız bir tercihi şart koşma. Ölçemediğin değeri `ÖLÇÜLEMEDİ` yaz ve denediğin yöntemi belirt.
- Geometri hatasını modelleyene, eksik şartı şartname yazarına, eksik referansı kaynak analistine ilet.
  Modeli kendin düzeltme. Üçüncü ret halinde kullanıcıya açık bulguları, sebepleri ve seçenekleri sun.
  Yeni bir inceleme turu başlatma.
