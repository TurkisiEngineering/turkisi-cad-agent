# Birimler ve eksenler

Bütün skill'lerin ve ajanların kullandığı ortak birim, eksen ve orijin kuralı. Bir program bu kuraldan farklı
çalışıyorsa programın kartı geçerlidir (aşağıda "Programa özel istisnalar").

## Varsayılan birimler

Program kartı (`programs/<program>/PROGRAM.md`, anahtar `units`) aksini söylemedikçe:

| Büyüklük | Birim | Raporda yazımı |
|---|---|---|
| uzunluk | mm | `80.00` |
| açı | derece | `90.00` |
| alan | mm² | `1234.5` |
| hacim | mm³ | `62832.0` |
| kütle | g | `45.2` |
| yoğunluk | g/cm³ | `1.24` |

- Radyan, inç, metre raporda kullanılmaz. Program bunlarla çalışıyorsa değer mm ya da dereceye çevrilir ve
  dönüşüm raporda bir satırla yazılır (ör. "program cm döndürdü, 10 ile çarpıldı").
- Kütle yalnız ölçülen hacim ile kaynaklı bir yoğunluktan hesaplanır. Yoğunluk ya şartnamede verilmiştir ya da bir
  bilgi kartının "Sayılar" tablosundan kaynağıyla alınır. Dönüşüm: 1 g/cm³ = 0.001 g/mm³.
- Sayılar tablolarda ondalık nokta ile yazılır (CAD çıktısıyla aynı, makine okuyabilsin). Ayrıntı:
  [output-format.md](output-format.md).

## Eksen yönleri

- Koordinat sistemi sağ el kuralına uyar.
- **Z yukarıdır.** XY düzlemi taban düzlemidir.
- Standart görünüşlerin bakış yönleri (ayrıntı `render-views` ve `technical-drawing` skill'lerinde):

| Görünüş | Bakan göz nerede | Bakış yönü |
|---|---|---|
| ön | -Y tarafında | +Y |
| üst | +Z tarafında | -Z |
| sağ | +X tarafında | -X |
| izometrik | (+X, -Y, +Z) köşesinde | parçanın merkezine |

## Orijin

Orijin her parçada şartnamede (`DESIGN_SPEC.md`) açıkça yazılır. Şartname söylemiyorsa şu sıra uygulanır:

1. Döner (eksenel simetrik) parça: dönme ekseni Z ekseni, taban yüzü Z=0.
2. XY'de simetrik prizmatik parça: taban yüzü Z=0, sınır kutusunun XY merkezi orijinde.
3. Simetrik olmayan parça: taban yüzü Z=0, orijin şartnamede adı verilen bir referans (bir köşe ya da bir delik
   ekseni). Seçilen referans şartnameye yazılır; sonraki bütün konum ölçüleri ona göredir.

Montajda her parça kendi orijininde modellenir; yerleşim montajda yapılır.

## Programa özel istisnalar

Programlar arasında birim ve eksen farkları olabilir: varsayılan yukarı eksen Y olabilir, iç birim cm ya da m
olabilir, açılar radyan dönebilir. Kural:

1. Programın `programs/<program>/conventions.md` dosyası ne diyorsa model o programda öyle kurulur.
2. Raporlanan her değer bu dosyadaki birimlere ve eksenlere çevrilir; dönüşüm raporda yazılır.
3. Program kartında `units: to-verify` yazıyorsa birim bilinmiyor demektir: ilk iş, boyutu bilinen bir kutu
   kurup ölçmek ve çıkan birimi rapora yazmaktır. Bu yapılmadan hiçbir boyut raporlanmaz.
4. Program dosyası taslaksa (`status: stub`) bunu kullanıcıya söyle, birimi yukarıdaki ölçüm yoluyla bul.

STEP ile program değiştirirken birim ve eksen kontrolü: `skills/step-exchange/SKILL.md`.
