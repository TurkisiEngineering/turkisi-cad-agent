# DESIGN_SPEC · <parca-adi> · r<n>

- Program: <program adı>
- Tarih: YYYY-MM-DD
- Hazırlayan: design-spec
- İstek: <kullanıcının isteği, bir iki cümle>

## 1 · Amaç ve bağlam

<Parça ne işe yarar, neye bağlanır, neyle eşleşir. 2-4 cümle.>

## 2 · Gereksinimler

| id | gereksinim | nasıl kontrol edilir | kaynak |
|---|---|---|---|
| R1 | <ölçülebilir cümle> | <D/V satırı ya da kontrol> | kullanıcı |

Notlar (ölçülemeyen istekler): <...>

## 3 · Orijin ve eksenler

- Birim: mm, açı derece (`shared/units-and-axes.md`).
- Z yukarı, sağ el. Taban yüzü: Z=0.
- Orijin: <ör. XY'de sınır kutusu merkezi | sol ön alt köşe | delik D5 ekseni>

## 4 · Boyut tablosu

| id | özellik | nominal | tolerans | birim | nasıl ölçülür | parametre | kaynak |
|---|---|---|---|---|---|---|---|
| D1 | dış genişlik X | 80.00 | ±0.10 | mm | sınır kutusu xmax-xmin | `width` | kullanıcı |
| D2 | delik çapı (4 adet) | 6.60 | belirtilmedi | mm | silindir yüzü yarıçapı × 2 | `hole_dia` | varsayım, Q1 |
| D3 | delik 1 ekseni X | -30.00 | ±0.10 | mm | silindir ekseni konumu | `hole_pitch_x` | kullanıcı |

Tolerans yazımı: `±0.10`, `+0.10/0`, `+0.2/-0.1`, yüzde ile `±0.5%`, yoksa `belirtilmedi`.

## 5 · Beklenen değerler (elle hesap, modelden önce)

| id | büyüklük | beklenen | tolerans | birim | nasıl ölçülür |
|---|---|---|---|---|---|
| V0 | katı sayısı | 1 | 0 | adet | katı sorgusu |
| V1 | hacim | <sayı> | <tolerans ve gerekçe> | mm³ | hacim aracı |
| V2 | sınır kutusu X | -40.00..40.00 | ±0.10 | mm | sınır kutusu xmin..xmax |
| V3 | sınır kutusu Y | -25.00..25.00 | ±0.10 | mm | sınır kutusu ymin..ymax |
| V4 | sınır kutusu Z | 0.00..10.00 | ±0.10 | mm | sınır kutusu zmin..zmax |

Aralık satırları (`a..b`) `cad-verify` tarafından iki uç ayrı ayrı karşılaştırılarak değerlendirilir.

Hacim hesabı:

```
plaka     80 × 50 × 10            = 40000.0
4 delik   4 × π × 3.3² × 10       =  1368.5
hacim     40000.0 - 1368.5        = 38631.5 mm³
ihmal     köşe yuvarlatmaları (etkisi küçük, toleransa dahil)
```

## 6 · Malzeme ve üretim

- Malzeme: <ad> (kaynak: kullanıcı | kart <id> satırı | aday, Q2)
- Üretim yöntemi: <enjeksiyon | CNC frezeleme | CNC tornalama | sac metal | FDM | SLA | SLS/MJF | basınçlı döküm>
- Adet: <...>

## 7 · İlgili bilgi kartları

| kart | durum | neden |
|---|---|---|
| <id> | stub / draft / reviewed | <...> |

## 8 · Açık sorular

| id | soru | cevap gelmezse varsayım | kritik mi |
|---|---|---|---|
| Q1 | Delik hangi vida için? | M6 geçiş deliği, çap 6.60 (kaynak gerekiyor) | evet |

## 9 · Değişiklik geçmişi

| tarih | revizyon | değişiklik |
|---|---|---|
| YYYY-MM-DD | r1 | ilk şartname |
