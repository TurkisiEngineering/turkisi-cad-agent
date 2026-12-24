# Işık ve kamera

Kamera ortografiktir. `azimuth` +X yönünden +Y yönüne, `elevation` XY düzleminden yukarı derece
cinsindendir. Varsayılan değerler -65 ve 36. Eğim 1 ile 90 arasında olmalı. `orbit` hareket boyunca
azimut değişimidir. 360° turda son kare ilkini yinelemez. Sabit kadraj için sıfır bırak.

Geniş ana ışık, arkada şerit ve yanda dolgu montaj zarfına göre ölçeklenir. Ortak kamera ölçeği tüm
karelerdeki parça köşelerinin izdüşümlerini kapsar. Uzun sökme hareketi ürünü kapalı pozda küçük
bırakabilir. Yakın plan için hareketsiz, ayrı bir JSON kullan. Kontrastlı kenar ve temas gölgesini
incele. `background` seçenekleri `slate`, `white` ve yalnız PNG için `transparent`.

`width` ve `height` 64 ile 4096 arasında çift piksel değerleri alır. `samples` kare başına Cycles
örnek sayısını belirler. Küçük deneme için `{"source":"mil.glb","width":480,"height":320,"samples":4}`
kullanılabilir. Varsayılan çıktı 960 × 640, 24 örnek. Parlak metallerde örnek sayısını artır.
`scene.blend` dosyasında ışıkları veya malzemeyi düzenlersen son çıktı özetleri geçersiz olur.
