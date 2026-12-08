---
name: design-review
description: Independent APPROVED or REVISE gate for a CAD model. Re-measures the model against DESIGN_SPEC.md instead of trusting earlier reports, inspects sections and views, and writes REVIEW_R<n>.md with findings (id, severity, measured evidence, fix). At most three rounds, then escalates to the user. Use when a model has passed cad-verify and is ready for review, or the user says tasarım incelemesi, gözden geçir, onay, kontrol et or review.
status: draft
---

# design-review

Amaç: Modeli, modelleyenden bağımsız bir gözle şartnameye karşı incelemek ve tek kelimelik bir karar vermek:
`APPROVED` ya da `REVISE`.

## Ne zaman kullanılır

- `cad-verify` son revizyon için `VERIFY_R<n>.md` yazdıktan ve bütün satırlar `GEÇTİ` olduktan sonra.
- Kullanıcı bir modelin onaylanmasını istediğinde.
- Bir REVISE turundan sonra düzeltilmiş revizyon geldiğinde.

`VERIFY_R<n>.md` içinde `KALDI` satırı varken inceleme başlamaz; model önce düzeltilir.

## Girdi

- `out/<parca-adi>/DESIGN_SPEC.md`
- Modelin son revizyonu `r<n>` ve `VERIFY_R<n>.md` (yalnız neyin ölçüldüğünü görmek için; sayıları kanıt değildir).
- Önceki turların `REVIEW_R*.md` dosyaları (varsa): açık bulgular kapanmış mı bakılacak.
- `MODEL_LOG.md`: modelleyenin neyi değiştirdiği.
- Programın ölçüm yolu: `programs/<program>/verify.md`, `skills/cad-<program>/SKILL.md`.
- Biçim: `shared/output-format.md` ("İnceleme kararı").

## Adımlar

1. **Tur numarasını belirle.** İlk inceleme tur 1. Önceki `REVIEW_R<k>.md` dosyaları varsa tur = son tur + 1.
   Tur 3'ten sonra yeni tur açılmaz (adım 9).
2. **Yeniden ölç, güvenme.** Önceki raporlardaki sayıları kopyalama. En az şunları kendin, programın skill'ine göre
   ölç: katı sayısı ve geçerlilik, hacim, sınır kutusu, ve D tablosundan seçtiğin satırlar:
   - bütün konum satırları (delik, boss, kanal),
   - toleransı en dar olan satırlar,
   - son turda değişen özelliklere ait satırlar,
   - önceki turda bulgu açılmış satırlar.
   Ölçümlerin `VERIFY_R<n>.md` ile farklı çıkarsa bu bir bulgudur (önem `kritik`): hangi ölçüm doğru, ikisi de
   yöntemiyle yazılır.
3. **Şartnameyi satır satır oku.** Her R gereksinimi için: model bunu karşılıyor mu, nasıl kontrol edildi.
   Ölçülemeyen gereksinim varsa bunu yaz (bulgu ya da açık soru).
4. **Bak.** Programın skill'ine göre en az şunları üret ve incele (`render-views` biçiminde, `views/` altına):
   - izometrik görünüş,
   - her ana eksende bir kesit (orta düzlemden ya da kritik özellikten geçen),
   - şartnamede iç detay varsa (cep, kanal, et kalınlığı) o detaydan geçen kesit.
   Görselde aradıkların: beklenmeyen boşluk ya da gövde, kopuk parça, ince et, ters yöne açılmış özellik, eksik
   yuvarlatma. Görsel bir sorunu gösterir; sorunun büyüklüğü ölçülerek bulguya yazılır.
5. **Model kalitesine bak.** Programın skill'ine göre: özellik adları (`shared/naming.md`), şartnamedeki ölçülerin
   parametreye bağlı olup olmadığı (bir parametreyi değiştirip modelin güncellendiğini ölç, sonra geri al),
   gereksiz ya da başarısız özellik var mı.
6. **Bulguları yaz.** Her bulgu bir satır: `RV<tur>-<sıra>`, önem, bulgu, kanıt (ölçülen sayı ve yöntemi ya da
   görsel dosyası), düzeltme (somut: hangi özellik, hangi değer). Önem değerleri `shared/output-format.md` içinde:
   `kritik`, `büyük`, `küçük`. Kanıtı olmayan bulgu yazılmaz; şüphe varsa ölç.
7. **Önceki bulguları kapat.** Önceki turun her bulgusu için: kapandı (yeniden ölçülen değerle) ya da açık.
8. **Karar ver.**
   - `APPROVED`: kritik ve büyük bulgu yok, şartnamedeki her D ve V satırı ölçülmüş ve `GEÇTİ`, önceki turların
     kritik ve büyük bulguları kapanmış.
   - `REVISE`: yukarıdakilerden biri sağlanmıyor. `ÖLÇÜLEMEDİ` ya da `AÇIK` satır varsa da `REVISE`; düzeltme
     sütununda kimin ne yapacağı yazılır (modelleyen mi, kullanıcı mı, şartname mi).
   Kararı `out/<parca-adi>/REVIEW_R<tur>.md` dosyasının ilk satırına yaz: `KARAR: APPROVED` ya da
   `KARAR: REVISE (tur <tur> / 3)`.
9. **Üç tur sınırı.** Tur 3 sonunda karar hâlâ `REVISE` ise dördüncü tura geçilmez. Raporun sonuna "Kullanıcıya
   dönüş" bölümü yaz: açık kalan bulgular, neden kapanmadıkları, seçenekler (şartnameyi değiştirmek, yöntemi
   değiştirmek, kabul etmek). Karar kullanıcınındır.

## Doğrulama

- [ ] Karar satırı dosyanın ilk satırında.
- [ ] Katı sayısı, hacim, sınır kutusu bu turda yeniden ölçüldü ve raporda yöntemiyle yazılı.
- [ ] Her bulgunun kanıt sütununda ölçülen sayı ya da görsel dosyası var.
- [ ] Her düzeltme somut (özellik ve değer).
- [ ] Önceki turun bulgularının hepsi kapandı ya da açık olarak listelendi.
- [ ] Görseller `views/` altında ve raporda dosya adlarıyla anılmış.

Dur koşulu: `APPROVED` yazıldı (sonraki adım `dfm-review`), ya da `REVISE` yazıldı ve bulgular modelleyene
devredildi, ya da tur 3 bitti ve kullanıcıya dönüldü.

## Tuzaklar

- Modelleyenin ya da verifier'ın raporunu okuyup "ölçülmüş, tamam" demek. Bağımsız inceleme yeniden ölçer.
- Render güzel diye onaylamak. Görsel doğruluğu kanıtlamaz.
- Belirsiz düzeltme yazmak ("deliği düzelt"). Doğrusu: "D4 deliğinin merkezini X=30.00 yap".
- Şartnamede olmayan bir tercihi kritik bulgu yapmak. Şartname dışı öneri `küçük` önemle yazılır ya da Q sorusu olur.
- Üç turdan sonra sessizce devam etmek.
- DFM konularını burada karara bağlamak. Üretilebilirlik `dfm-review` adımıdır; burada yalnız not düşülür.

## İlgili bilgi kartları

İnceleme şartnameye karşı yapılır, kart açmak gerekmez. Şartnamede kart kimliği geçen bir gereksinim varsa
(ör. `snap-fits`, `pcb-mounting`) o kartın "CAD'de doğrula" bölümü kullanılır; kart stub ise bunu raporda yaz.
