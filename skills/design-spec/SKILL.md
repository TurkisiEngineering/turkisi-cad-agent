---
name: design-spec
description: Write or update DESIGN_SPEC.md for a new part, an edit, a reconstruction or an independent design review. Translate the request into checkable requirements, per-feature dimensions with tolerances, expected geometry and open questions. Use for şartname, tasarım isteği, gereksinim or model revizyonu.
status: draft
---

# design-spec

`shared/workflow.md` içindeki görev türünü kontrol et. Yeni parça, değişiklik, tersine mühendislik ve
tasarım onayı için `DESIGN_SPEC.md` gerekir. Salt ölçüm veya görsel talebine kendiliğinden tasarım ekleme.

## Girdi ve sürüm

- `REQUEST.md` içindeki özgün isteği, verilen çizimleri ve eşleşen parça bilgilerini oku.
  Tersine mühendislikte önce reverse-analyst'in `RE_INTAKE.md` ve `PARAM_TABLE.md` raporlarını al.
- `out/<parca-adi>/` içinde `skills/design-spec/references/design-spec-template.md` şablonunu kullan.
  Örnek verileri gerçek işin bilgileriyle değiştir. Seçilen programı ve revizyonu başlığa yaz.
- Değişiklikte önceki şartnameyi koru. Etkilenen satırları güncelle, değişiklik geçmişine işle, korunacak
  özellikleri açıkça belirt. Kimlikleri yeniden kullanma (`shared/naming.md`). Küçük bir değişiklikte de
  beklenen değerleri güncelle ve modelin tamamını doğrulama ile bağımsız incelemeye gönder.
- Mevcut modelin onayı isteniyorsa ölçütleri özgün istek veya bağımsız bir şartnameden al. İncelenen
  modelin ölçülerini kendi kabul hedeflerine dönüştürme.

## Gereksinimler ve boyutlar

1. Parçanın işlevini, eşleştiği yüzleri, birimi, yönleri ve orijini yaz (`shared/units-and-axes.md`).
2. `id | gereksinim | nasıl kontrol edilir | kaynak` tablosunda `R1` ile başla. Özgün isteğin her şartını
   bir satıra bağla. Kontrol sütununda D/V kimliklerini veya tekrarlanabilir kontrolü belirt. Nitel
   tercihleri kaybetme. Kabulü etkiliyorlarsa somut bir ölçüt iste.
3. `D1` ile başlayan boyut tablosunda her özelliğe sayısal nominal, tolerans, birim, ölçüm yöntemi,
   parametre ve kaynak yaz. Bir hücrede tek ölçü bulunsun. Her delik için çap, X ve Y ayrı kimlikler
   alır. Aynı parametreyle oluşturulan kopyalar da ayrı ayrı ölçülür. Desen adedini ayrıca denetle.
4. Toleransı yalnız kullanıcıdan, eşleşme şartından veya dayanağı olan bilgi kartından al. Yüzde,
   simetrik ya da asimetrik toleransı şablondaki biçimde yaz. Tolerans bilinmiyorsa `belirtilmedi`
   yazıp Q sorusu aç. Bu satır `AÇIK` kalır ve şartnamenin devrini engeller. Sıfır yalnız kesin eşitlik
   gerektiğinde yazılır.
5. Tersine mühendislikte her boyutu `PARAM_TABLE.md` içindeki ilgili kaynağa bağla. Ayrılan bağımsız
   kontrolleri, gerekli kapsamı ve kabul ölçütlerini R tablosuna ekle. İncelemeye ayrılan değerleri
   parametre seçerken kullanma. Ölçüm belirsizliği tasarım toleransını belirlemez.

## Beklenen geometri

Modelden önce bağımsız hesap yap. Hesabı, dayanağını ve varsa ihmal edilen ayrıntıların etkisini
tablonun altında göster. Tolerans hücrelerine yalnız karşılaştırıcının okuyacağı değerleri yaz.

| Kimlik | Beklenen | Ölçüm yolu |
|---|---|---|
| `V0` | Tasarımdaki katı adedi, tolerans 0 | Katı sorgusu |
| `V1` | Eklenen ve çıkarılan hacimlerin elle hesaplanan toplamı | Hacim aracı |
| `V2`, `V3`, `V4` | Sırasıyla X, Y, Z eksenlerinde `min..max` | Sınır kutusunun iki ucu |
| `V5` | 1, tolerans 0, birim adet | CAD çekirdeğinde tüm katılar geçerliyse 1, geçersizse 0 |

Geçerlilik sorgusu desteklenmiyorsa ölçüm aşamasında `ÖLÇÜLEMEDİ` yazılır. Beklenen değer
hesaplanamıyorsa eksik girdiyi sor. Hacim veya sınır kutusu toleransını sonuçlara bakarak genişletme.

## Malzeme, üretim ve bilgi kartları

Yöntem ve malzeme istenmişse veya bir tasarım kararını etkiliyorsa kaynağıyla belirt. DFM kapsamındaysa
yöntemi netleştir. Kapsam dışı üretim bilgileri için modellemeyi bekletme.

1. `knowledge/INDEX.md` içinde yalnız `when_to_use` alanı işe uyan kartları seç.
2. Kullanılan her değeri R veya D kimliğiyle, kart kimliğiyle, "Sayılar" satırıyla, birimi ve satırın
   kaynağıyla kaydet. Kartın kapsamını malzeme, işlem ve ölçü aralığı bakımından denetle.
3. "CAD'de doğrula" adımını ilgili kontrol veya ölçüm yöntemine taşı. Kart stub ise kullanıcıya söyle.
   Gerekli satır yoksa veya kaynaklar çelişiyorsa sayı verme, açık soru yaz.

## Devir kontrolü

- Özgün isteği satır satır karşılaştır. R ve D tabloları dolu, kimlikler tekil, V0 ile V5 arasındaki
  tüm satırlar mevcut olmalı. Tüm D/V satırlarında sayısal hedef, birim ve yöntem bulunmalı.
- Q tablosunda yalnız açık soruları tut. Kritik soruyu kullanıcıya yönelt. Yanıt geldiğinde etkilenen
  satırları güncelle ve soruyu kimliği, yanıtı ve kaynağıyla değişiklik geçmişine taşı.
- Kritik soru, eksik tolerans veya eksik kabul ölçütü varken şartnameyi taslakta tut.
  Özetinde beklenen hesapları ölçüm sonuçlarından ayır, açık konuları ve etkilenen satırları belirt.
- Koşullar sağlandığında görev türüne göre cad-modeler'a ya da mevcut model için verifier'a devret.
