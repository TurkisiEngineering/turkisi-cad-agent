# CAD girişini hazırla

JSON ve model aynı klasörde olmalı. Yalnız modelin dosya adını yaz. İlk geçişte `--inspect` kullan.
`manifest.json` içindeki `nodes` nesne adlarını, ebeveynleri ve ilk dünya matrislerini listeler.
Eş adları Blender ayırabilir. Hareketi tam olarak içe alınmış ada bağla.

| Kaynak | Yol | Kontrol |
|---|---|---|
| STEP veya STP | Başlatıcı Python ortamına `python -m pip install cadquery==2.8.0` kur. CLI, CadQuery ile mm cinsinden açar ve ara `transfer.glb` üretir. | Montaj adları, tekrarlar ve üst konumları karşılaştır. Kaynakta birleştirilmiş parçalar kendiliğinden ayrılmaz. |
| GLB 2.0 | Yalnız gömülü verili ve hareketsiz rijit montaj. Blender'ın glTF içe aktarıcısı eksenleri ve metreyi çevirir. | İkinci kez ölçekleme veya eksen dönüşü yapma. Harici URI, animasyon, iskelet, kamera ve ışıkları kaynaktan çıkar. |
| STL | Z yukarı. JSON'a `"stl_unit":"mm"`, `"m"` veya `"in"` ekle. | STL birim veya montaj ağacı vermez. Tek gövde için uygundur. |

STEP tessellation ayarları `tolerance=.03` ve `angularTolerance=.1` olarak sabittir.
Üçgenleştirmede özgün yüzey, özellik ağacı, tolerans, bağlantı ve malzeme bilgileri kaybolabilir.
Dosyaların güvenilir yerel kopyalarını kullan. Özellikle STEP yan referanslarını önceden denetle.
Blender alt süreci bir güvenlik sanal makinesi değildir.

`span_m` ve `center_m` Blender nesne sınır kutularından hesaplanan yaklaşık sahne zarfıdır.
Asimetrik eksenleri ve bilinen bir uzunluğu kontrol et. Gerçek ölçüleri kaynak CAD'de ayrıca doğrula.
Montajdan iki parçanın dünya konumunu, tekrar eden elemanların sayısını ve üst düğümün dönüşünü
karşılaştır. Eşleşme kurulamazsa dur. [CadQuery aktarımı](https://cadquery.readthedocs.io/en/latest/importexport.html)
ve [Blender glTF](https://github.com/KhronosGroup/glTF-Blender-IO) başvuru kaynaklarıdır.
