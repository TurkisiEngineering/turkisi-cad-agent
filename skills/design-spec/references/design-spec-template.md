# DESIGN_SPEC · <parca-adi> · r<n>

- Program: <program adı>
- Tarih: YYYY-MM-DD
- Hazırlayan: spec-writer
- İstek: REQUEST.md

> Bu şablondaki plaka ve toleranslar örnek bir isteğe aittir. Ölçüm sonucu veya genel tasarım kuralı
> olarak kullanma. İşe ait değerleri, kaynakları ve hesapları yazdıktan sonra bu notu kaldır.

## 1 · Amaç ve bağlam

Örnek kullanıcı, üzerinde tek geçiş deliği bulunan dikdörtgen bir plaka istiyor.
Parçanın işlevini ve eşleştiği yüzleri bu bölüme yaz.

## 2 · Gereksinimler

| id | gereksinim | nasıl kontrol edilir | kaynak |
|---|---|---|---|
| R1 | Plaka tek bir geçerli katı olacak. | D1, D2, D3 ve V0 ile V5 arasındaki tüm kontroller | örnek istek |
| R2 | Z doğrultusunda bir adet geçiş deliği bulunacak. | D4, D5, D6, D7 ve eksenden geçen kesitte iki yüze açılma kontrolü | örnek istek |

## 3 · Orijin ve eksenler

- Birim: mm, açı derece (`shared/units-and-axes.md`).
- Z yukarı, sağ el. Taban yüzü Z=0.
- Orijin: taban dikdörtgeninin merkezi.

## 4 · Boyut tablosu

| id | özellik | nominal | tolerans | birim | nasıl ölçülür | parametre | kaynak |
|---|---|---|---|---|---|---|---|
| D1 | genişlik X | 80.00 | ±0.10 | mm | yan yüzler arası X mesafesi | `width` | örnek istek |
| D2 | derinlik Y | 50.00 | ±0.10 | mm | ön ve arka yüz arası Y mesafesi | `depth` | örnek istek |
| D3 | kalınlık Z | 10.00 | ±0.10 | mm | taban ile üst yüz arası mesafe | `thickness` | örnek istek |
| D4 | delik 1 çapı | 8.00 | +0.10/0 | mm | silindir yarıçapı × 2 | `hole_dia` | örnek istek |
| D5 | delik 1 ekseni X | -30.00 | ±0.10 | mm | silindir ekseninin X konumu | `hole_x` | örnek istek |
| D6 | delik 1 ekseni Y | 10.00 | ±0.10 | mm | silindir ekseninin Y konumu | `hole_y` | örnek istek |
| D7 | geçiş deliği sayısı | 1 | 0 | adet | iki yüze açılan delikleri topolojiden say | `hole_count` | örnek istek |

Tolerans biçimleri arasında `±0.10`, `+0.10/0`, `+0.2/-0.1` ve `±0.5%` bulunur.
Kaynak yoksa `belirtilmedi` yaz ve açık soru ekle.

## 5 · Beklenen değerler (elle hesap, modelden önce)

| id | büyüklük | beklenen | tolerans | birim | nasıl ölçülür |
|---|---|---|---|---|---|
| V0 | katı sayısı | 1 | 0 | adet | katı sorgusu |
| V1 | hacim | 39497.345175 | ±0.5% | mm³ | hacim aracı |
| V2 | sınır kutusu X | -40.00..40.00 | ±0.10 | mm | sınır kutusu xmin..xmax |
| V3 | sınır kutusu Y | -25.00..25.00 | ±0.10 | mm | sınır kutusu ymin..ymax |
| V4 | sınır kutusu Z | 0.00..10.00 | ±0.10 | mm | sınır kutusu zmin..zmax |
| V5 | katı geçerliliği | 1 | 0 | adet | CAD çekirdeğinde tüm katılar geçerliyse 1, geçersizse 0 |

Örnek istekte hacim için ±0.5%, sınır kutusunun her ucu için ±0.10 mm kabul edilmiştir.
Hacim ve sınır kutusu aşağıdaki nominal değerlerden hesaplanır.

```
plaka    80 × 50 × 10            = 40000 mm³
delik    π × (8 / 2)² × 10       = 160π mm³
hacim    40000 - 160π            ≈ 39497.345175 mm³
X        -80/2 .. 80/2           = -40 .. 40 mm
Y        -50/2 .. 50/2           = -25 .. 25 mm
Z        taban .. taban + 10     = 0 .. 10 mm
```

## 6 · Malzeme ve üretim

- Malzeme, yöntem ve adet örnek isteğin kapsamı dışında.
- Üretim koşulları ilgiliyse yöntemi, malzemeyi, adedi ve dayanaklarını yaz.

## 7 · İlgili bilgi kartları

Örnek istekte kart kullanılmadı. Kullanılan her sayı için ayrı satır ekle.

| kart | durum | Sayılar satırı | değer ve birim | satırın kaynağı | bağlı R/D | CAD'de doğrula |
|---|---|---|---|---|---|---|

## 8 · Açık sorular

Yalnız yanıt bekleyen sorulara Q kimliği ver. Kritik mi sütununa `evet` veya `hayır` yaz.

| id | soru | cevap gelmezse varsayım | kritik mi |
|---|---|---|---|

## 9 · Değişiklik geçmişi

| tarih | revizyon | değişiklik |
|---|---|---|
| YYYY-MM-DD | r1 | İlk şartname |
