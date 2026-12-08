---
name: dfm-review
description: Design for manufacturing review of an approved CAD model for one chosen process (injection moulding, CNC milling or turning, sheet metal, FDM, SLA, SLS or MJF, die casting). Opens only the matching knowledge cards through knowledge/INDEX.md, measures the model against each card rule and writes DFM_REVIEW.md. Numbers come only from a card's Sayılar table; a stub card is not a source. Use when manufacturability matters or the user says DFM, üretilebilirlik, kalıp, enjeksiyon, sac metal, talaşlı imalat, CNC, döküm or 3B baskı.
status: draft
---

# dfm-review

Amaç: Onaylanmış modeli seçilen üretim yöntemine göre incelemek: hangi kartın hangi kuralına uyuyor, hangisine
uymuyor, ölçerek.

## Ne zaman kullanılır

- `design-review` `APPROVED` verdikten sonra.
- Kullanıcı bir parçanın belirli bir yöntemle üretilip üretilemeyeceğini sorduğunda.
- Yöntem değiştiğinde (ör. FDM prototipten enjeksiyona geçiş): her yöntem için ayrı rapor.

## Girdi

- `out/<parca-adi>/DESIGN_SPEC.md`: malzeme, üretim yöntemi, adet.
- Onaylanmış revizyon `r<n>` ve `REVIEW_R<k>.md` (`KARAR: APPROVED`).
- `knowledge/INDEX.md` ve yalnız seçilen kartlar.
- Programın ölçüm yolu: `programs/<program>/verify.md`, `skills/cad-<program>/SKILL.md`.
- Biçim: `shared/output-format.md` ("DFM raporu").

## Kaynak kuralı

- Bu skill sayı içermez. Her sınır değeri bir bilgi kartının **"Sayılar"** tablosundan, o satırın birimi ve
  kaynağıyla alınır.
- `status: stub` olan kart kaynak değildir. Stub kartın kuralı raporda `KAYNAK YOK` olarak yazılır; ajan genel
  bilgisinden sayı koyarak boşluğu doldurmaz.
- Kartta kural var ama "Sayılar" tablosunda o kuralın satırı yoksa yine `KAYNAK YOK`.
- Kullanıcı bir sınır değeri verirse (ör. "atölyemiz en az 1.5 mm et istiyor") kullanılır; kaynak sütununa
  "kullanıcı" yazılır.

## Adımlar

1. **Yöntemi belirle.** Şartnamenin "Malzeme ve üretim" bölümünden. Yazmıyorsa kullanıcıya sor; yöntem
   seçilmeden DFM yapılmaz. Birden çok yöntem isteniyorsa her biri için ayrı rapor.
2. **Kartları seç.** `knowledge/INDEX.md` tablosunu oku. `when_to_use` sütunu yönteme ve parçaya uyan kartları
   seç; bütün alanı yükleme. Başlangıç adayları (INDEX'te güncel adı ve durumu kontrol et):

| Yöntem | Aday kartlar |
|---|---|
| plastik enjeksiyon | `injection-moulding-dfm`, `draft-and-parting-lines`, `ribs-bosses-wall-thickness`, `undercuts-and-side-actions` |
| CNC frezeleme | `cnc-milling-dfm`, `hole-design` |
| CNC tornalama | `cnc-turning-dfm`, `hole-design` |
| sac metal | `sheet-metal-design`, `sheet-metal-dfm` |
| FDM | `fdm-dfm`, `printed-tolerances-and-clearances` |
| SLA | `sla-dfm`, `printed-tolerances-and-clearances` |
| SLS / MJF | `sls-mjf-dfm`, `printed-tolerances-and-clearances` |
| basınçlı döküm | `die-casting-dfm`, `draft-and-parting-lines` |

   Parçada klips, vida kulesi, insert, menteşe varsa ilgili kartı da ekle (`snap-fits`,
   `threaded-inserts-and-bosses`, `living-hinges` ...). Seçtiğin kartları ve durumlarını raporun başına yaz.
3. **Kart durumunu bildir.** Seçilen kartlardan stub olanları kullanıcıya hemen söyle. Hepsi stub ise rapor yine
   yazılır: hangi kontrollerin yapılması gerektiği listelenir, sonuç sütunu `KAYNAK YOK` olur, ölçülebilen
   değerler (ör. en ince et) yine ölçülüp yazılır. Böylece kart dolunca karar hemen verilebilir.
4. **Kuralları listele.** Her kartın "Temel kurallar" ve "Kontrol listesi" bölümlerinden bu parçaya uygulanan
   kuralları çıkar. Her kural için kartın "CAD'de doğrula" bölümü ne ölçülmesi gerektiğini söyler.
5. **Ölç.** Her kural için modelde ilgili değeri programın skill'ine göre ölç (et kalınlığı kesitte, çıkma açısı
   yüz normali ile açma yönü arasında, iç köşe yarıçapı, delik derinliği / çap oranı, bükme yarıçapı ...). Ölçüm
   yöntemleri: `skills/cad-verify/references/measurement-methods.md`. Ölçemediğin değer `ÖLÇÜLEMEDİ`.
   Kartın gerektirdiği yönü (kalıp açma yönü, baskı yönü, bükme yönü) önce yaz; ölçüm buna göredir.
6. **Karşılaştır.** Ölçülen değer ile kartın "Sayılar" satırı: `UYGUN` / `UYGUN DEĞİL`. Kart değeri sütununa
   sayıyı, birimini ve kart kimliğini yaz.
7. **Düzeltme öner.** Her `UYGUN DEĞİL` için somut düzeltme (özellik ve hedef değer, değerin kaynağı kart satırı).
   Düzeltme şartnameyi bozuyorsa bunu yaz; karar kullanıcınındır.
8. **Raporu yaz.** `out/<parca-adi>/DFM_REVIEW.md`: rapor başlığı, yöntem ve yön, seçilen kartlar ve durumları,
   DFM tablosu, özet satırı (`Sonuç: 4 UYGUN, 1 UYGUN DEĞİL, 0 ÖLÇÜLEMEDİ, 6 KAYNAK YOK.`).

## Doğrulama

- [ ] Yöntem ve kalıp açma / baskı / bükme yönü raporda.
- [ ] Yalnız yönteme uyan kartlar açıldı; her kartın durumu yazılı.
- [ ] Her sınır değerinin kart kimliği ve kaynağı var; stub karttan sayı yok.
- [ ] Her ölçülen değerin yöntemi yazılı.
- [ ] Her `UYGUN DEĞİL` için somut düzeltme.

Dur koşulu: rapor yazıldı. `UYGUN DEĞİL` varsa model düzeltmesi için kullanıcıya ya da cad-modeler'a dönülür;
düzeltmeden sonra `cad-verify` ve gerekiyorsa `design-review` yeniden çalışır.

## Tuzaklar

- Kart stub diye "bilinen" değeri ezberden yazmak. Yasak: `KAYNAK YOK`.
- Bütün DFM kartlarını açmak. Yalnız yönteme uyanlar.
- Ölçmeden "et kalınlığı uygun" demek. En ince yer kesitte ölçülür; birden çok kesit gerekebilir.
- Yönü yazmadan çıkma açısı ya da destek yorumu yapmak.
- STL üzerinden ölçüp kesin değer gibi yazmak: mesh yaklaşıktır, ölçüm katı model üzerinde yapılır.
- DFM düzeltmesini şartnameye sormadan uygulamak. Bu skill öneri yazar, modeli değiştirmez.

## İlgili bilgi kartları

Kartlar yukarıdaki tablodan ve `knowledge/INDEX.md` üzerinden seçilir. Malzeme sorusu için `plastics-selection`,
`metals-selection`, `material-properties-table`; tolerans için `printed-tolerances-and-clearances`,
`general-tolerances-iso-2768`.
