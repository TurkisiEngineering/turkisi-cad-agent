# Ölçüm yöntemleri

Şartnamenin `nasıl ölçülür` sütununda kullanılan yöntem adları ve her birinin programdan bağımsız tarifi.
Her programın `programs/<program>/verify.md` dosyası bu yöntemlerin o programdaki karşılığını verir. Karşılık
yoksa yöntem o programda `ÖLÇÜLEMEDİ` olur ve nedeni yazılır.

| Yöntem | Ne ölçer | Programdan bağımsız tarif | Dikkat |
|---|---|---|---|
| katı sorgusu | katı sayısı | modeldeki katı gövdeleri say | yüzey ve kabuk gövdeleri katı sayılmaz |
| geçerlilik | modelin geçerli olması | programın geometri kontrolü (geçerli, kapalı, kendini kesmeyen) | kontrol yoksa `ÖLÇÜLEMEDİ` |
| hacim aracı | hacim | katının kesin hacmi | mesh üzerinden hacim yaklaşık olabilir, raporda belirt |
| sınır kutusu | xmin..xmax, ymin..ymax, zmin..zmax | katının eksenlere hizalı sınır kutusu | bazı araçlar kutuyu pay bırakarak ya da mesh'ten verir |
| silindir ekseni | delik ya da mil konumu | silindirik yüzün eksen noktası ve yönü, topoloji sorgusundan | ağırlık merkezinden konum çıkarma |
| silindir yarıçapı | delik ya da mil çapı | silindirik yüzün yarıçapı × 2 | dişli delikte modellenen çap diş dibi değil, matkap çapı olabilir |
| iki yüz mesafesi | kalınlık, aralık | iki paralel düzlem yüz arasındaki en kısa mesafe | yüzler paralel değilse açı da yaz |
| kesit | et kalınlığı, iç ölçü | belirtilen düzlemde kesit al, kesitte iki kenar arası mesafe | kesit düzlemi raporda yazılır (ör. Y=0) |
| açı | iki yüz ya da iki kenar arası açı | yüz normalleri ya da kenar yönleri arasındaki açı | 90 ile 270 karışmasın, hangi tarafın ölçüldüğü yazılır |
| topoloji sayımı | delik, nervür, kenar sayısı | belirli tipteki yüzleri ya da özellikleri say | görselden sayma |
| çakışma hacmi | montajda iki parçanın kesişimi | iki katının kesişim hacmi | yalnız programın boolean kesişimi varsa |
| sapma | tarama ile model farkı | `reverse-engineering` skill'i | |

Yeni bir yöntem gerekiyorsa önce bu tabloya eklenir, sonra şartnamede kullanılır.
