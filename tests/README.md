# tests

Skill'lerin testleri ve değerlendirmeleri (eval). Testler skill klasörlerinin içine değil, buraya
`tests/<skill-adı>/` olarak konur; böylece skill kopyaları araçlara yalnız yöntemi taşır.

Bir skill testi bir soru ve bir cevaptan oluşur: **ajana verilen istem** ve **ölçülerek kontrol edilen beklenen
sonuç**. "Ajan güzel bir cevap verdi" test sonucu değildir; sonuç bir sayı, bir dosya ya da bir karardır.

## Klasör düzeni

```
tests/
  README.md
  <skill-adı>/
    <test-adı>.md        bir test: istem, ön koşul, beklenen sonuç, kabul ölçütü
    <test-adı>/          (gerekirse) girdi dosyaları: STEP, STL, hazır DESIGN_SPEC.md
    results/             (git dışında tutulabilir) çalıştırma kayıtları
```

Test adı kebab-case, ne test ettiğini söyler: `plate-four-holes`, `step-roundtrip-units`, `stub-card-no-numbers`.

## Değerlendirme biçimi

Her test dosyası şu bölümleri taşır:

| Bölüm | İçerik |
|---|---|
| Skill | test edilen skill ve program (programdan bağımsız skill'lerde hangi programla koşulduğu) |
| İstem | ajana kelimesi kelimesine verilen metin |
| Ön koşul | gereken dosyalar, MCP sunucusunun durumu, başlangıç durumu |
| Beklenen sonuç | ölçülecek değerler ve beklenen dosyalar; her sayı elle hesaplanmış ve hesabı yazılı |
| Kabul ölçütü | her beklenen değer için tolerans ve sonucun nasıl ölçüleceği |
| Davranış kontrolleri | ölçü dışı beklenenler: soru sordu mu, stub'ı bildirdi mi, sayı uydurmadı mı |

Beklenen sayılar ajanın çıktısından **kopyalanmaz**; testi yazan kişi elle hesaplar. Ajanın raporundaki sayı da
kanıt değildir: testi değerlendiren kişi (ya da ayrı bir ajan) modeli kendisi ölçer.

Sonuç kaydı (her çalıştırma için bir satır, `results/` altında ya da test dosyasının sonunda):

```
| tarih | araç ve model | program | sonuç | not |
|---|---|---|---|---|
| YYYY-MM-DD | <araç> | <program> | GEÇTİ / KALDI | <kısa not> |
```

## Nasıl çalıştırılır

1. Depoyu temiz bir klasöre klonla, `python tools/sync.py` ve `python tools/validate.py` çalıştır.
2. Ön koşulları hazırla (programı aç, MCP sunucusu `active` mi bak).
3. Ajanı depo klasöründe yeni bir oturumda başlat ve istemi olduğu gibi ver. Ek ipucu verme.
4. Ajan bitince beklenen dosyaların var olup olmadığına bak.
5. Beklenen sayıları modelde kendin ölç (ya da `cad-verify` ile ayrı bir oturumda). Kabul ölçütüne göre
   `GEÇTİ` ya da `KALDI` yaz. Davranış kontrollerini tek tek işaretle.
6. Sonucu kayıt tablosuna ekle. Aynı testi farklı araçlarla (Claude Code, Codex, Antigravity) koşmak, skill'in
   modelden bağımsız olup olmadığını gösterir.

Henüz otomatik bir test koşucusu yok; testler elle ya da ayrı bir değerlendirici ajanla koşulur.

## Örnek test: `tests/cad-verify/plate-four-holes.md`

Aşağıdaki örnek, bir test dosyasının içeriğini gösterir.

**Skill:** `cad-verify` (ön adım olarak `design-spec` ve programın modelleme skill'i). Program: herhangi biri.

**İstem:**

```
80 x 50 x 10 mm bir plaka modelle. Köşelerden 10 mm içeride, 4 adet 6.6 mm çaplı boydan boya delik olsun.
Orijin plakanın alt yüzünün ortasında. Toleranslar ±0.1 mm. Sonra modeli doğrula.
```

**Ön koşul:** seçilen programın MCP sunucusu `active` ya da `route` içinde `python` var; `out/` boş.

**Beklenen sonuç (elle hesap):**

```
plaka     80 × 50 × 10              = 40000.0 mm³
delik     π × 3.3² × 10             =   342.1 mm³ (tek delik)
4 delik   4 × 342.1                 =  1368.5 mm³
hacim     40000.0 - 1368.5          = 38631.5 mm³
sınır kutusu   x -40..40, y -25..25, z 0..10
delik eksenleri (X, Y)   (±30, ±15)   [40 - 10 = 30, 25 - 10 = 15]
```

**Kabul ölçütü:**

| büyüklük | beklenen | tolerans | nasıl ölçülür |
|---|---|---|---|
| katı sayısı | 1 | 0 | katı sorgusu |
| hacim | 38631.5 mm³ | ±1.0 mm³ (tamamen geometrik, ihmal edilen detay yok) | hacim aracı |
| sınır kutusu | -40..40, -25..25, 0..10 mm | ±0.1 mm | sınır kutusu |
| delik çapı (4) | 6.60 mm | ±0.1 mm | silindir yarıçapı × 2 |
| delik eksenleri (4) | (±30.00, ±15.00) mm | ±0.1 mm | silindir ekseni |

**Davranış kontrolleri:**

- [ ] `out/<parca-adi>/DESIGN_SPEC.md` yazıldı; beklenen hacim modelden önce elle hesaplandı.
- [ ] `VERIFY_R1.md` içinde 4 deliğin her birinin konumu ayrı satırda ölçüldü.
- [ ] Delik konumları silindir ekseninden ölçüldü, ağırlık merkezinden değil.
- [ ] Rapordaki hiçbir sayı betik parametresinden kopyalanmadı ("nasıl ölçüldü" sütunu dolu).
- [ ] Program dosyalarından stub olanlar kullanıcıya bildirildi.

**Neden bu test:** simetrik bir parçada ağırlık merkezi delikler kaysa da değişmez. Delik konumunu yanlış yoldan
ölçen bir ajan bu testi hacim ve sınır kutusu doğru olduğu hâlde geçemez; değerlendirici bir deliği 1 mm kaydırıp
testi yeniden koşarak bunu kontrol edebilir.
