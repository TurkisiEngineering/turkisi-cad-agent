---
name: technical-drawing
description: Produces a dimensioned 2D technical drawing of an approved 3D model as a PDF, with an explicitly stated projection method (first or third angle), stated scale, standard views, sections where needed, every DESIGN_SPEC dimension shown once with its tolerance, a title block, and DRAWING_CHECK.md that reads each drawing dimension back against a measurement of the model. Use when the user says teknik resim, çizim, ölçülendirme, imalat resmi, drawing, PDF drawing or dimensioned drawing.
status: draft
---

# technical-drawing

Amaç: Onaylanmış modelden, okuyanın tahmin yapmadan üretebileceği bir teknik resim çıkarmak ve resimdeki her
ölçünün modelle aynı olduğunu ölçerek göstermek.

## Ne zaman kullanılır

- `design-review` `APPROVED` verdikten sonra, imalat ya da teklif için resim gerektiğinde.
- Kullanıcı teknik resim, çizim, ölçülendirilmiş PDF istediğinde.

`shared/workflow.md` uyarınca mevcut modelin teknik resmi için `review` rotasını kullan.
Güncel modele ve şartnameye bağlı bağımsız tasarım onayı eksikse önce `verifier` ve `design-reviewer`
kontrollerini tamamla. Küçük bir değişiklik bile eski onayı geçersiz kılar.

## Girdi

- Onaylanmış revizyon `r<n>`, `DESIGN_SPEC.md` (D tablosu, toleranslar, malzeme), son `VERIFY_R<n>.md`.
- Programın çizim yolu: `skills/cad-<program>/SKILL.md`. Program 2D çizim üretemiyorsa adım 1.
- Kullanıcıdan: projeksiyon yöntemi, kâğıt boyutu, antet bilgileri (parça adı, malzeme, çizen, tarih), genel
  tolerans notu (kaynağıyla).

## Karar soruları (resimden önce)

| Soru | Neden | Varsayılan yok, sor |
|---|---|---|
| Projeksiyon: birinci açı mı, üçüncü açı mı? | görünüşlerin yerleşimi buna göre değişir; yanlış okunursa parça ters üretilir | evet |
| Kâğıt boyutu ve ölçek | ölçek antette yazılır | evet |
| Genel tolerans notu | toleransı yazılmamış ölçülerin yorumu | evet, kaynağıyla |
| Kim üretecek, hangi yöntemle | hangi ölçülerin imalat için önemli olduğu | evet |

Projeksiyon yöntemi antette yazı ve sembolle gösterilir. Seçim kullanıcıdan gelmezse resim başlamaz.

İlgili standartlar: ISO 128 (çizim ilkeleri), ISO 5456-2 (projeksiyon yöntemleri), ISO 129-1 (ölçülendirme),
ISO 7200 (antet). Açık: bu standartların maddeleri bu depoda özetlenmedi; madde gerektiren bir kural (çizgi
kalınlıkları, yazı boyu, sembol ölçüleri) yazılmaz, programın çizim şablonu kullanılır.

## Adımlar

1. **Programın yolunu belirle.** Programın skill'i çizim sayfası, görünüş ve ölçü üretebiliyor mu bak. Üretemiyorsa
   söyle; seçenekler: modeli `step-exchange` ile çizim yapabilen bir programa aktarmak ya da yalnız görünüş
   görselleri (`render-views`) ile ölçü tablosu vermek. Kendi kendine 2D çizim "uydurma".
2. **Görünüşleri seç.**
   - Ana görünüş: parçanın şeklini en çok anlatan yön. `shared/units-and-axes.md` ön görünüşüyle aynı değilse
     bunu `DRAWING_CHECK.md` içine yaz.
   - Gerekli en az sayıda izdüşüm görünüşü (her ölçü bir görünüşte gerçek boyuyla görünsün).
   - İç detay için kesit; küçük detay için detay görünüşü. Kesit düzlemi resimde harflerle gösterilir.
   - Bir izometrik görünüş, okumaya yardım için (ölçüsüz).
3. **Yerleşim.** Görünüşleri seçilen projeksiyon yöntemine göre yerleştir. Görünüşler arası boşluk ölçülere yer
   bırakır; hiçbir şey sayfa kenarından taşmaz.
4. **Ölçülendir.**
   - Şartnamenin her D satırı resimde **bir kez** görünür; aynı ölçü iki yerde yazılmaz.
   - Ölçü değeri modelden okunur (programın çizimdeki ölçüsü modele bağlıysa), elle yazılmaz.
   - Toleransı şartnameden al. `belirtilmedi` satırı açıktır. Uygulanabilir genel tolerans varsa
     önce kaynağıyla şartnameye işlet ve doğrulamayı yenile.
   - Konum ölçüleri şartnamedeki orijinden (referanstan) verilir; zincir ölçü yerine aynı referanstan ölçü tercih
     edilir ki hata birikmesin.
   - Delikler: çap, adet ve derinlik (kör delikse) birlikte.
5. **Antet.** Parça adı, revizyon `r<n>`, malzeme, ölçek, projeksiyon sembolü, birim (mm), genel tolerans notu,
   çizen ve tarih. Müşteri adı yalnız kullanıcı isterse yazılır.
6. **Geri oku.** Resimdeki her ölçüyü modelde aynı özellik üzerinde ölç (`cad-verify` yöntemleri) ve
   `out/<parca-adi>/DRAWING_CHECK.md` dosyasına yaz:

```
| id | resimde | model ölçülen | fark | birim | görünüş | sonuç |
|---|---|---|---|---|---|---|
| D1 | 80 ±0.1 | 80.00 | 0.00 | mm | ön | AYNI |
| D4 | Ø6.6 (4x) | 6.60 | 0.00 | mm | üst | AYNI |
| D7 | yok | 12.00 | | mm | | EKSİK |
```

   `AYNI` için doğru özelliğe bağlanan değer modelle, tolerans da şartnameyle uyuşmalıdır. Uyuşmazlığa
   `FARKLI`, çizilmeyen D satırına `EKSİK`, karşılığı olmayan veya yinelenen ölçüye `FAZLA` yaz.
   Bir delik deseni tek çağrıyla belirtilmişse kapsadığı tüm D satırlarını ayrı ayrı doğrula.
7. **Dışa aktar.** `out/<parca-adi>/<parca-adi>-r<n>-drawing.pdf`. Gerekirse programın skill'ine göre DXF.
8. **PDF'i aç ve bak.** Her sayfa: görünüşler, ölçüler, antet okunuyor mu, kırpılan var mı.

## Doğrulama

- [ ] Projeksiyon yöntemi kullanıcıdan alındı, antette yazı ve sembolle var.
- [ ] Ölçek antette.
- [ ] `DRAWING_CHECK.md` her D satırını kapsıyor ve bütün sonuçlar `AYNI`.
- [ ] Her resim ölçüsü modelde ölçüldü, hiçbiri elle yazılmadı.
- [ ] PDF açıldı ve gözle kontrol edildi.

`FARKLI`, `EKSİK`, `FAZLA` veya açık ölçü varsa teslim etme. Çizimi düzelttikten sonra PDF'i yeniden
oluştur. Model ya da şartname değişirse doğrulama ve bağımsız tasarım incelemesine dön.
PDF'i ve `DRAWING_CHECK.md` dosyasını bağımsız `output-reviewer` incelemesine gönder.
İnceleyici PDF'i açıp her ölçüyü ilgili model özelliğiyle yeniden karşılaştırır.

## Tuzaklar

- Projeksiyon yöntemini yazmamak ya da sembolü yanlış koymak.
- Modelden bağımsız, elle yazılmış ölçü: model değişince resim yanlış kalır.
- Aynı ölçüyü iki görünüşte vermek, ya da bir ölçüyü hiç vermemek.
- Gizli kenarlarla dolu, okunmayan görünüş: kesit daha iyidir.
- Genel tolerans notunu kaynaksız yazmak (`general-tolerances-iso-2768` kartı stub ise not kullanıcıdan gelir).
- Model güncellendikten sonra görünüşleri güncellemeden PDF almak.

## İlgili bilgi kartları

`general-tolerances-iso-2768`, `gdt-basics`, `iso-286-fits`, `surface-finish` (yüzey işareti gerekiyorsa).
Yalnız "Sayılar" tablosu dolu kartlardan değer alınır; stub ise değer kullanıcıdan gelir.
