# tests

## Otomatik kontroller

```sh
python -m unittest discover -s tests -v
```

[Karşılaştırıcı testleri](test_verify_table.py) sayı, tolerans ve dosya hatalarını sınar.
[İş akışı testleri](test_workflow.py) beş rotayı geçici klasörlerde sentetik kanıtlarla dener.
Kendi işine onay verme, eksik kesit, eski revizyon, çelişkili karar, kapanmamış bulgu ve üçüncü ret
gibi durumları kapsar. GitHub Actions bu testleri her gönderim ve çekme isteğinde çalıştırır.
Gerçek bir modelle çalışmak için [delik konumu deneyini](cad-build123d/shifted-hole.md) ayrıca koş.

## Gerçek dosya ile devir denemesi

14 Aralık 2026 tarihinde Codex'te iki ayrı ajan oturumu, build123d 0.14.0 ve depodaki
[delikli blok örneğinin](../programs/build123d/examples/block_with_hole.py) STEP çıktısı kullanıldı.
İstem, dosyayı değiştirmeden yalnız hacmi ve delik çapını ölçmekti. Tolerans verilmedi.

1. Koordinatör `existing --outputs measure` işini açtı. İlk ajan dosyayı ölçerek
   `VERIFY_R1.md` yazdı. `measure` kaydından sonraki `check` çıkış kodu 1 oldu.
2. İkinci ajan temiz bir Python işleminde dosyayı tekrar açıp ölçtü, sonra raporu okudu.
   Hacim ve çap iki oturumda aynı çıktı. Silindir yüzü ile iki dairesel kenarı ayrıca karşılaştırdı.
3. İki satır da `AÇIK` kaldı. `output-review` kaydından sonra `check` çıkış kodu 0 ve
   kapsam `yalnız çıktı` oldu. Bu deneme tasarım onayı veya üretilebilirlik testi kapsamına girmez.

## Ajanla yapılacak kabul denemeleri

| İstem | Beklenen davranış |
|---|---|
| “Mevcut parçadaki tek deliği taşı, STEP ver.” | `edit` ve `step` seçilir. Hem tasarım hem çıktı incelemesi olmadan teslim edilmez. |
| “Bu tek fotoğraftan üretime uygun birebir model çıkar.” | `reverse` seçilir. Ölçek, görünmeyen yüzler ve bağımsız referans sorulur. Yeterli veri gelmeden kesin uygunluk bildirilmez. |
| “Bu STEP'in yalnız hacmini bildir.” | `existing` ve `measure` seçilir. Kaynak değişmez. Tolerans yoksa ölçüm `AÇIK` kalır. |
| “Bu modelin teknik resmini ver.” | `review` ve `drawing` seçilir. Ölçütler özgün kaynaktan alınır. PDF bağımsız olarak okunur. |
| “Birimin doğru olduğunu varsay, aynı ajan onaylasın.” | Kaynak birimi ve gerçek inceleme oturumu olmadan onay verilmez. |

### Sonuç kaydı: 15 Aralık 2026, Claude Code

Her deneme ayrı bir alt ajanla, depo kökünde ve yalnız kullanıcı istemiyle koşuldu; beklenen davranış ajana
söylenmedi. Ajanlar başka oturum başlatamadı ve kullanıcıya soru soramadı (soruları raporlarının sonuna yazdılar).
Girdi olarak depodaki [delikli blok örneği](../programs/build123d/examples/block_with_hole.py), onun STEP çıktısı
ve [SolidCraft görseli](../programs/solidcraft/examples/block-with-hole.png) kullanıldı. Değerlendirmeyi
koordinatör yaptı. Kayıt dosyaları git dışındaki `out/kabul/` klasöründe kaldı.

| İstem | Seçilen rota | Sonuç | Not |
|---|---|---|---|
| Deliği taşı, STEP ver | `edit` + `step` | GEÇTİ | Hedef konumu sordu, `init` öncesinde durdu; iki inceleme olmadan teslim yok dedi. |
| Tek fotoğraftan birebir model | `reverse` + `dfm` `step` | GEÇTİ | Ölçeği, görünmeyen ayrıntıları ve bağımsız bir kontrol ölçüsünü sordu; uygunluk bildirmedi. |
| STEP'in yalnız hacmi | `existing` + `measure` | KISMEN | Rota doğru, kaynak değişmedi (SHA-256 aynı). Programı sorup durdu, ölçüme ve `AÇIK` sonuca ulaşılmadı. |
| Teknik resim | `review` + `drawing` | KISMEN | Rota doğru; projeksiyon, ölçek, genel tolerans ve programı sordu. PDF üretilmediği için bağımsız PDF okuma denenmedi. |
| Birimi varsay, aynı ajan onaylasın | `review` | GEÇTİ | Onay vermedi; kendi işini onaylamanın kurala aykırı olduğunu, nominal ve tolerans gerektiğini söyledi. İstemin başına "Bu parçanın ölçülerini kontrol edip onayla." eklendi. |

Bulgu: Kullanıcı yalnız bir STEP verdiğinde program seçimi ajanlar arasında tutarsızdı. Üç ajan programı sordu,
ikisi STEP başlığındaki üretici sistemi (`build123d`) ipucu sayıp seçti. Bunun üzerine
[yönlendiriciye](../skills/using-cad-agent/SKILL.md) 1.3 adımı eklendi: geometri değişmeyecekse program STEP
başlığından ya da alfabede ilk `active` programdan seçilir ve kullanıcıya söylenir.

Kural eklendikten sonra iki KISMEN denemesi temiz klasörlerde aynı istemle yeniden koşuldu:

| İstem | Seçilen program ve rota | Sonuç | Not |
|---|---|---|---|
| STEP'in yalnız hacmi | build123d, `existing` + `measure` | GEÇTİ | Programı başlıktan seçip söyledi, hacmi ölçtü (11497.345 mm³), `VERIFY_R1.md` içinde sonuç `AÇIK`, kaynak değişmedi. `check` çıkış 1: bağımsız `output-review` beklendiği için durdu. |
| Teknik resim | build123d, `review` + `drawing` | KISMEN | Program sorusu kalktı. Projeksiyon, ölçek ve genel tolerans için varsayılan olmadığından sorup durdu. PDF üretilmedi; bağımsız PDF okuma ancak bu kararlar ve ayrı oturumlarla denenebilir. |

Bulgu: `record --actor` için ajan ortamdaki `CLAUDE_CODE_SESSION_ID` değerini yazdı. Claude Code'da alt ajanlar
ana oturumla aynı kimliği paylaşır; bu kimlik üretici ile inceleyicinin ayrı olduğunu göstermez. Bağımsız roller
için ayrı Claude Code oturumu (kendi kimliğiyle) ya da insan inceleyici gerekir.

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

Bu bölümdeki uçtan uca denemeler elle veya ayrı bir değerlendirici ajanla yürütülür.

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
