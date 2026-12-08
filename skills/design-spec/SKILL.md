---
name: design-spec
description: Turns a design request into DESIGN_SPEC.md before any modelling, with numbered requirements, a numbered dimension table (id, feature, nominal, tolerance, unit, how it is measured), the hand-computed expected volume and bounding box, origin, material and process, and open questions. Use when a new part or assembly is requested, when requirements are vague, or when the user says şartname, gereksinim, tasarım isteği, ölçüler or spec.
status: draft
---

# design-spec

Amaç: İsteği, modelden önce, ölçülebilir bir şartnameye (`DESIGN_SPEC.md`) çevirmek. Şartnamedeki her satır
sonradan `cad-verify` ile ölçülür; ölçülemeyecek satır şartnameye yazılmaz.

## Ne zaman kullanılır

- Yeni bir parça ya da montaj istendiğinde, modellemeye başlamadan önce.
- İstek belirsizse (ölçü yok, malzeme yok, nereye takılacağı belli değil).
- Var olan bir parçada büyük değişiklik istendiğinde (yeni revizyon için şartname güncellenir).

Küçük değişikliklerde (bir delik ekle) yeni şartname yazılmaz: mevcut `DESIGN_SPEC.md` içine yeni `D<n>` satırı
ve değişiklik notu eklenir.

## Girdi

- Kullanıcının isteği: metin, eskiz, foto, var olan parça, eşleşeceği parçalar (vida, PCB, rulman).
- Seçilen program (`using-cad-agent`). Şartname programdan bağımsızdır; program yalnız başlıkta yazılır.
- Şablon: `skills/design-spec/references/design-spec-template.md`.
- Birim ve eksen kuralları: `shared/units-and-axes.md`. Kimlikler: `shared/naming.md`.

## Adımlar

1. **İş klasörünü aç.** Parça adını `shared/naming.md` kuralıyla seç, `out/<parca-adi>/` oluştur.
2. **Şablonu kopyala.** `references/design-spec-template.md` dosyasını `out/<parca-adi>/DESIGN_SPEC.md` olarak
   yaz ve başlığını doldur.
3. **Amaç ve bağlam.** Parçanın ne işe yaradığını, neye bağlandığını, neyle eşleştiğini 2-4 cümleyle yaz.
4. **Gereksinimler (R tablosu).** Her gereksinim bir satır, ölçülebilir ya da kontrol edilebilir:
   "R2: 4 adet vida ile sabitlenir" iyi; "R2: sağlam olsun" değil. Ölçülemeyen istekleri (ör. "şık görünsün")
   gereksinim değil not olarak yaz.
5. **Orijin ve eksenler.** Orijinin nerede olduğunu ve parçanın eksenlere göre duruşunu yaz
   (`shared/units-and-axes.md`, "Orijin" sırası). Bütün konum ölçüleri bu orijine göredir.
6. **Boyut tablosu (D tablosu).** Her ölçü bir satır:
   - `id` (`D1`, `D2` ...), `özellik`, `nominal`, `tolerans`, `birim`, `nasıl ölçülür`, `parametre`, `kaynak`.
   - Konum ölçüsü orijine göre ve eksen adıyla yazılır: "D5: sol üst delik ekseni X=-30.00, Y=20.00".
   - Tekrarlanan özellikler tek satırda adetle yazılabilir ama her örneğin konumu ayrı satırda ölçülür
     (4 delik = 1 çap satırı + 4 konum satırı).
   - `tolerans` boş bırakılmaz. Kullanıcı vermediyse ve kaynaklı bir genel tolerans yoksa satıra `belirtilmedi`
     yaz ve bir `Q` sorusu aç; `cad-verify` bu satırı `AÇIK` olarak raporlar.
   - `kaynak`: ölçü nereden geldi (kullanıcı, eşleşen parçanın veri sayfası, bilgi kartı satırı, varsayım).
     Varsayım ise açıkça "varsayım" yaz ve Q sorusu aç.
   - `nasıl ölçülür`: `cad-verify` için yöntem (sınır kutusu, silindir ekseni, iki yüz mesafesi, kesit, hacim).
7. **Beklenen değerler (V tablosu), elle hesapla.** Modelden önce, kâğıt hesabıyla:
   - `V0` katı sayısı (genelde 1).
   - `V1` hacim: parçayı basit cisimlere ayır (kutu, silindir, prizma), topla, çıkar. Hesabı adım adım
     şartnameye yaz; yuvarlatma ve pah gibi küçük detayları ihmal ettiysen bunu ve yaklaşık etkisini yaz.
   - `V2` sınır kutusu: xmin..xmax, ymin..ymax, zmin..zmax.
   - Her V satırına tolerans ver. Hacim toleransı, elle hesapta ihmal edilen detayları karşılayacak kadar olur ve
     gerekçesi yazılır. Bu hesap model hatalarını yakalamak içindir: ölçülen hacim beklenenden uzaksa bir özellik
     eksik ya da fazladır.
8. **Malzeme ve üretim yöntemi.** Malzeme ve yöntem kullanıcıdan gelir. Gelmediyse aday yaz, Q sorusu aç.
   Yöntem `dfm-review` adımında hangi bilgi kartlarının açılacağını belirler.
9. **İlgili bilgi kartları.** `knowledge/INDEX.md` içinde `when_to_use` sütunu işe uyan kartları seç, kimliklerini
   yaz. Kart `stub` ise yanına "stub" yaz; ondan sayı alma.
10. **Açık sorular (Q tablosu).** Bilinmeyen her şey bir soru. Soru, cevap gelmezse kullanılacak varsayımla
    birlikte yazılır.
11. **Kullanıcıya göster.** Özet: R ve D satır sayısı, beklenen hacim ve sınır kutusu, açık sorular.
    Kritik soru (ana ölçü, yöntem) cevapsızsa modellemeye geçme.

## Doğrulama

Şartname tamam sayılmadan önce kontrol et:

- [ ] Her D satırında nominal, birim, `nasıl ölçülür` dolu; tolerans ya dolu ya `belirtilmedi` + Q sorusu.
- [ ] Orijin yazılı ve bütün konum ölçüleri ona göre.
- [ ] V0, V1, V2 elle hesaplanmış, hesap adımları yazılı.
- [ ] Her varsayım bir Q satırına bağlı.
- [ ] Bilgi kartından alınan her sayı kart kimliği ve satırıyla; stub karttan sayı yok.
- [ ] Hiçbir satır "sağlam", "yeterli", "uygun" gibi ölçülemeyen bir kelimeyle bitmiyor.

Dur koşulu: kontrol listesi tamam ve kullanıcı kritik soruları cevapladı (ya da varsayımları kabul etti).

## Tuzaklar

- Toleransı uydurmak. Kaynak yoksa `belirtilmedi` + Q.
- Beklenen hacmi modelden ölçüp şartnameye yazmak. Hacim modelden **önce** elle hesaplanır, yoksa hiçbir şeyi
  yakalamaz.
- Konum ölçüsünü "ortada" diye yazmak. Sayı ve eksenle yaz.
- Eşleşen parçanın ölçüsünü ezberden yazmak (vida başı, PCB delik aralığı). Kaynağı veri sayfası ya da kullanıcı
  ölçümü olmalı; yoksa Q sorusu.
- Tek dosyada birden çok parçayı karıştırmak. Montajda her parçanın kendi D tablosu olur.

## İlgili bilgi kartları

Kart seçimi işe göre `knowledge/INDEX.md` üzerinden yapılır. Şartnamede sık gerekenler: `general-tolerances-iso-2768`,
`iso-286-fits`, `fasteners-and-threads`, `material-properties-table`, `plastics-selection`, `metals-selection`.
Hepsi yalnız "Sayılar" tablosu doluysa sayı kaynağıdır.
