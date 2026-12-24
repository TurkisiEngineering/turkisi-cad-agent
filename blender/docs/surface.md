# Sunum için modelleme ve yüzey

Kaynak CAD'in pahlarını ve özel normallerini korumak için varsayılan `bevel_mm` sıfırdır.
Pozitif değer tüm sunum mesh'lerine açı sınırlı Bevel ve Weighted Normal ekler. Ölçeği eşit
olmayan parçalarda işlem durur. Üçgenli yüzeyde kırık yansıma veya dar detay kaybı görürsen kapat.
Kalıcı delik, pah ve imalat ölçüsü değişikliklerini kaynak CAD'e yönlendir.

`materials` sözlüğünde anahtar tam mesh adıdır. `*` varsayılanı belirler. Eşleşmeyen parçalar
özgün GLB malzemelerini korur. Örnek kullanım
`"materials":{"*":"steel","Housing":"graphite","InputWheel":"orange"}`.
Ek seçenekler `aluminum`, `copper`, `rubber` ve `ceramic`.
Renk ve pürüzlülük görsel tercihtir. İşlenmiş metalde nesneye bağlı yönlü gürültü pürüzlülüğü değiştirir.
Boyalı kapakta üst katman yansıması kullanılır. Malzemeler Principled BSDF düğümlerinde düzenlenebilir.

UV ve PBR haritaları için gömülü GLB kullan. Renk haritasını sRGB, metalik ve pürüzlülüğü Non-Color,
normal haritasını OpenGL yönünde hazırlayıp önizle. Üstüne hazır malzeme atama. İki açıda doku kaymasını,
delik siluetini, parlaklık izini ve tekrar eden parçaların bağımsız renklerini kontrol et.

[Parametrik örnek](../examples/drive.py) profil noktalarından dişli, gövde, bilezik, delik ve
altıgen yuvalı baş üretir. Deneme geometrisidir. Boyutlandırılmış imalat tasarımı sunmaz.
