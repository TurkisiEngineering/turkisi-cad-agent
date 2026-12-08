---
name: reverse-engineering
description: Rebuilds clean, editable CAD from a physical part, 3D scan, mesh (STL, OBJ, PLY) or photos plus caliper measurements. Follows intake, unit check, alignment to datums, measurement by sections and primitive fits, design intent with a documented rounding rule, a parameter table that becomes DESIGN_SPEC.md, rebuild in the chosen program, and a measured scan to CAD deviation check. Use when the user mentions tersine mühendislik, tarama, 3B tarama, STL, mesh, scan, kumpas ölçüsü or rebuilding a part from measurements.
status: draft
---

# reverse-engineering

Amaç: Elde olan bir parçadan (tarama, mesh, foto, kumpas ölçüsü) düzenlenebilir, parametrik bir CAD modeli kurmak
ve modelin parçaya ne kadar uyduğunu ölçerek göstermek. Mesh'i katıya "sarmak" bu skill'in işi değildir; amaç
tasarım niyetini yeniden kurmaktır.

## Ne zaman kullanılır

- Girdi bir tarama, STL/mesh, foto seti ya da kumpasla ölçülmüş bir parça olduğunda.
- Kırık ya da çizimi kaybolmuş bir yedek parça yeniden üretilecekken.
- Bir mesh'ten ölçü alınacakken (delik çapı, eksen, düzlem).

## Girdi

- Tarama ya da mesh dosyası (varsa), birimi biliniyorsa birimi.
- Fotolar (ölçek için yanında cetvel ya da bilinen bir nesne ile).
- Kumpas / mikrometre ölçüleri: hangi özellik, hangi değer, hangi aletle.
- Parçanın işlevi: neye takılıyor, hangi ölçüler eşleşme ölçüsü.
- Seçilen program ve skill'i (`using-cad-agent`). Mesh ölçümü programın kendisinde ya da ayrı bir mesh aracında
  yapılabilir; hangisi kullanıldıysa rapora yazılır.

## Adımlar

### 1. Kabul (intake)

1. Dosyaları `out/<parca-adi>/girdi/` altına koy, bir şey silme ya da üzerine yazma.
2. Mesh'in temel bilgilerini al ve `out/<parca-adi>/RE_INTAKE.md` dosyasına yaz: üçgen sayısı, kapalı (watertight)
   mi, kaç parça, sınır kutusu.
3. **Birim kontrolü.** Mesh dosyaları çoğu zaman birim taşımaz. Sınır kutusunu bir kumpas ölçüsüyle karşılaştır;
   10, 25.4 ya da 1000 kat fark birim hatasıdır. Kumpas ölçüsü yoksa kullanıcıdan bir ölçü iste.
4. Taramanın kapsamadığı yerleri (delik içleri, alt yüz, parlak yüzeyler) not et: bu yerlerin ölçüsü taramadan
   değil kumpastan gelir.

### 2. Hizalama (datum)

Tarama rastgele bir konumda gelir. Ölçmeden önce parça `shared/units-and-axes.md` eksenlerine oturtulur:

1. Birincil referans: en büyük ya da işlevsel olarak en önemli düz yüze düzlem uydur; normalini +Z yap, yüzü Z=0'a koy.
2. İkincil referans: ikinci bir düz yüz ya da iki deliğin eksenlerini birleştiren çizgi: X eksenine hizala.
3. Orijin: işlevsel bir özellik (ana delik ekseni, simetri düzlemi).
4. Dönüşümü (döndürme ve öteleme) `RE_INTAKE.md` içine yaz ve uydurma kalıntısını (düzleme uzaklık RMS'i gibi)
   ölçüp yaz. Model sonunda bu çerçevede kurulur; gerekirse ters dönüşümle tarama çerçevesine de verilir.

### 3. Ölçme

1. **Kesitler.** Ana eksenlerde ve her özellikten geçen kesitler al; kesit eğrilerinden uzunluk, yarıçap, açı ölç.
2. **İlkel uydurma.** Düzlem, silindir, koni, küre uydur: delik ekseni ve çapı, yüz düzlemleri. Her uydurmanın
   kalıntısını (RMS, en büyük sapma) yaz; kalıntı büyükse o yüz o ilkel değildir.
3. **Desenler.** Tekrarlanan özelliklerin adedini ve aralığını say (döner desende açı, doğrusal desende adım).
4. **Kumpas önceliği.** Kritik ve eşleşme ölçülerinde kumpas ölçüsü taramadan önce gelir. İkisi arasındaki farkı
   yaz; fark büyükse hangisinin yanlış olduğunu bulmadan devam etme.

### 4. Tasarım niyeti ve yuvarlama

Ölçülen değer tasarımcının çizdiği değer değildir: tarama gürültüsü, aşınma, büzülme vardır. Her ölçü için:

1. Ölçüm belirsizliğini yaz: uydurma kalıntısından ya da aletten. Açık: tarayıcı ve kumpas doğruluğu için bu
   depoda kaynaklı sayı yok; belirsizlik ölçümün kendisinden (kalıntı, tekrar ölçüm farkı) ya da kullanıcının
   verdiği alet doğruluğundan alınır.
2. Aday nominal: yakın bir yuvarlak değer, standart bir boyut (vida, rulman, kama: kaynağı bir bilgi kartı ya da
   veri sayfası olmalı) ya da eşleşen parçanın ölçüsü.
3. **Kural:** aday nominal ölçülen değerden belirsizlik kadar uzaktaysa ya da daha yakınsa seçilir; değilse
   ölçülen değer (makul hassasiyetle) nominal olur ve bu not edilir.
4. Simetri, paralellik, diklik, eş merkezlilik gibi niyetleri ölçüyle kontrol et (iki yüz arası açı, iki eksen
   arası mesafe); ölçü niyete belirsizlik içinde uyuyorsa niyet kabul edilir.
5. Parametre tablosunu `out/<parca-adi>/PARAM_TABLE.md` dosyasına yaz:

```
| id | özellik | ölçülen | belirsizlik | kaynak | seçilen nominal | kural | not |
|---|---|---|---|---|---|---|---|
| D2 | delik çapı | 8.07 | 0.05 | silindir uydurma, RMS 0.02 | 8.00 | yuvarlak değer, fark belirsizlik içinde | |
| D3 | delik aralığı | 40.02 | 0.03 | iki eksen arası | 40.00 | yuvarlak değer | |
| D6 | et kalınlığı | 2.37 | 0.10 | kesit Y=0 | 2.40 | | aşınma olabilir, Q1 |
```

### 5. Şartname ve model

1. `design-spec` ile `DESIGN_SPEC.md` yaz: D tablosu `PARAM_TABLE.md` içindeki seçilen nominallerden, tolerans
   kullanıcıdan ya da eşleşme gereğinden (yoksa `belirtilmedi` + Q). Beklenen hacim elle hesaplanır.
2. Programın skill'ine göre modeli kur: yeni, temiz özelliklerle; mesh yüzlerini katıya çevirerek değil.
3. `cad-verify` ile modeli şartnameye karşı ölç.

### 6. Sapma kontrolü

1. Model ile tarama aynı çerçevede olmalı (adım 2). Modeli taramaya ayrıca hizalama (ICP gibi) yapıldıysa
   bunu yaz; hizalama sapmayı gizleyebilir.
2. İşaretli mesafe ölç: taramanın noktalarından modelin yüzeyine ve modelden taramaya, iki yönde.
3. Rapor `out/<parca-adi>/DEVIATION_R<n>.md`: ortalama, standart sapma, en büyük pozitif ve negatif sapma,
   seçilen bant içinde kalan nokta yüzdesi, bant dışında kalan bölgelerin listesi ve nedeni (aşınma, taramanın
   görmediği yer, modelleme hatası). Mümkünse renkli sapma görseli (`render-views` adlandırmasıyla).
4. Bant: şartnamede ya da kullanıcıdan. Açık: tarama ile CAD arasında kabul bandı için kaynaklı bir sayı bu
   depoda yok; bant verilmezse istatistikler yazılır, karar verilmez.
5. Bant dışı bölge bir modelleme hatasıysa model düzeltilir ve 5-6 tekrarlanır.

## Doğrulama

- [ ] Birim bir kumpas ölçüsüyle kontrol edildi.
- [ ] Hizalama dönüşümü ve kalıntısı yazılı.
- [ ] `PARAM_TABLE.md` içinde her ölçünün kaynağı, belirsizliği ve seçim kuralı var.
- [ ] Kritik ölçüler kumpasla teyit edildi ya da teyit edilemediği yazıldı.
- [ ] `cad-verify` raporu ve `DEVIATION_R<n>.md` yazıldı; sapma iki yönde ölçüldü.

Dur koşulu: model şartnameye göre `GEÇTİ` ve sapma raporu yazıldı; bant verildiyse bant dışı bölgelerin her
birinin nedeni açıklandı.

## Tuzaklar

- Mesh'in birimini mm sanmak.
- Ölçülen değeri olduğu gibi model ölçüsü yapmak (8.07 mm delik). Niyet çoğu zaman yuvarlak ya da standart değerdir;
  ama belirsizlik dışındaki bir değeri "yuvarlak olsun" diye seçmek de yanlıştır.
- Aşınmış ya da kırık bölgeden ölçü almak.
- Taramanın görmediği yeri (delik dibi) taramadan ölçmek.
- Modeli taramaya en iyi uyacak şekilde hizalayıp sapmayı küçük göstermek: hizalama referansları önce seçilir.
- Mesh'i doğrudan katıya çevirip "parametrik model" demek.

## İlgili bilgi kartları

Standart boyut için: `fasteners-and-threads`, `bearings`, `shafts-and-keys`. Tolerans için: `iso-286-fits`,
`general-tolerances-iso-2768`. Yalnız "Sayılar" tablosu dolu kartlardan değer alınır.
