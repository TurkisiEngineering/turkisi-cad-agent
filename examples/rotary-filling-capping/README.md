# Örnek proje: döner tablalı şişe dolum ve kapak kapatma makinesi

[← turkisi-cad-agent](../../README.md) · [Bütün SolidWorks dosyaları](https://github.com/TurkisiEngineering/makinalar/tree/main/dolum-kapatma-makinasi) · [Video](https://github.com/TurkisiEngineering/makinalar/blob/main/dolum-kapatma-makinasi/gorseller/calisan-makina.mp4)

![Koruma kabini gizlenmiş makine çalışıyor: şişeler dolum karuselinden kapatma karuseline geçiyor](images/running.gif)

Saatte 7200 şişe hedefiyle tasarlanmış, sürekli döner bir makine. Şişe bant, helezon ve giriş yıldızından geçip
24 istasyonlu dolum karuseline girer. Aktarma yıldızında kapağını alır, 8 başlıklı kapatma karuselinde kapağı
sıkılır ve çıkış yıldızından banda döner. Yol boyunca hiç durmaz.

Modeli Claude, SolidWorks 2024'ün programlama arayüzü (COM API) üzerinden betiklerle kurdu. Bu iş depodaki
skill'ler ve ajan rolleriyle yapılmadı; SolidWorks şu an desteklenen programlar arasında değil. Burada, aynı ilkenin
(modelleyen kendi işini denetlemez) büyük bir montajda ne kazandırdığını göstermek için duruyor.

![Makinenin patlatılmış görünüşü](images/exploded.jpg)

## Çakışma taraması temizdi, makine yine de geçmedi

Grup montajlarında ilişki hatası ve açıklanmayan çakışma yoktu. Ayrı oturumda çalışan denetçiler sekiz grubun
ilk denetiminde yine de 8 kritik ve 18 orta bulgu çıkardı. Kritik olanlar:

| Yer | Bulgu | Düzeltme |
|---|---|---|
| Kapatma karuseli, tabla | Cıvata 58 mm, gireceği aralık 36 mm: takılamıyor | Üstten uzun cıvata |
| Kapatma karuseli, manyetik kavrama | Kavramayı mile bağlayan parça yok, düşebilir | Göbeğe 2 setskur, milde düz freze |
| Kapatma karuseli, sıkma halkası | Halkanın dişleri kapağa değmiyor (Ø31,4, kapak Ø31) | Diş uçları Ø30,4 |
| Dolum karuseli, tetik pimi | Dönen kapak duran pime 0,34 mm yaklaşıyor, cıvata boşluğu 0,5 mm | Boşluk 1,84 mm |
| Ana tahrik, redüktör mili | Mili aşağı doğru tutan yüzey yok | Segman, cıvata ve pul |
| Ana tahrik, ana kavrama | Kavrama altta boşta, düşerse tahrik kesilir | İki göbekte setskur |
| Şase, pano kutusu | Kutu yerindeyken somunlara el girmiyor | Kaynak somunu |
| Kabin, hatalı şişe oluğu | Oluk, muhafazası ve kapısı hiçbir yere bağlı değil | Kulak, konsol ve menteşe |

Parçalar iç içe girmediği için bunları çakışma taraması göstermez. Denetçiler şu soruları sordu: Cıvata yerine girebiliyor mu,
anahtar sığıyor mu? Parçayı eksen boyunca ne tutuyor? Merkezleyen yüzey var mı? Dönerken en dar aralık kaç mm?

Son denetimde açık kritik ya da orta bulgu kalmadı, üç küçük not kaldı.

## Makine

| Büyüklük | Değer | Dayanak |
|---|---|---|
| Kapasite | 7200 şişe/saat | Tasarım hedefi, denenmedi |
| Şişe ve kapak | 250 ml, Ø60 x 150 mm; Ø28 vidalı kapak | Varsayım |
| Zarf | 3414 x 2220 x 1934 mm, kapılar kapalı | CAD ölçümü |
| İmalat parçası | 313 çeşit | Dosya sayımı |
| Montaj | 28 dosya, 8 ana grup | Dosya sayımı |
| Ana montaj | 81 ilişki, hata 0 | CAD ölçümü |
| Ana tahrik | 0,75 kW motor-redüktör, dişli ve triger kayış | Hesap |

SolidWorks dosyaları yaklaşık 200 MB olduğu için bu depoya konmadı. Parçalar, montajlar ve malzeme listesi
[makinalar](https://github.com/TurkisiEngineering/makinalar/tree/main/dolum-kapatma-makinasi) deposundadır.

## Neyi kanıtlamıyor

- Prototip yok, makine imalata hazır değil. Dolum hassasiyeti, tork ve kuvvet sonuçları hesaptır.
- Şişe ve kapak ölçüleri varsayımdır. Büyük tabla rulmanı, kavramalar ve kapı switchleri gibi ürünler henüz seçilmedi.
- Risk değerlendirmesi yapılmadı. Emniyet uzaklıkları ikincil kaynaklardan alındı.
- Karuseller kendi grup montajlarında döndürülerek tarandı, ana montaj içinde taranmadı.
- Kablo, hortum, ekran, butonlar ve ikaz lambası montajda yok.

Görseller SolidWorks modelinin geometrisinden Blender ile üretildi. İçi görünsün diye animasyonda koruma kabini gizlendi.
Animasyon tasarım hızının yaklaşık üçte ikisiyle oynar. Şişe ve kapaklar yalnız görselde var; renkler ve patlatma mesafeleri sunum içindir.
