# Örnek proje: altı istasyonlu burç montaj makinesi

[← turkisi-cad-agent](../../README.md) · [Bütün CAD dosyaları ve raporlar](https://github.com/TurkisiEngineering/turkisi-cad-hub/tree/main/yayinlar/2026-12-22-opus-56-cad/otomasyon) · [Canlı yayın](https://www.youtube.com/watch?v=BYmoY9qsriU)

![Muhafazası gizlenmiş makine bir çevrim boyunca çalışıyor: tabla dönüyor, robot parça taşıyor, pres burcu basıyor](images/running.gif)

Tek elektrik motoru dokuz kamı ve bir Cenevre mekanizmasını döndürür. Ana milin her turunda tabla 60° ilerler,
robot yeni parçayı yükler, makine bir burcu deliğe presler ve bitmiş parçayı oluğa atar.
Makineyi Claude Opus 5.6, bu depodaki ajan rolleriyle SolidCraft'ta sıfırdan tasarladı.

İstasyonlar sırayla: S1 yükleme, S2 merkezleme, S3 burç besleme, S4 presleme, S5 burç yüksekliği kontrolü, S6 tahliye.

![Makinenin patlatılmış görünüşü](images/exploded.jpg)

## 28 ölçü geçti, makine onay almadı

İkinci revizyonda şartnamedeki 28 ölçünün hepsi tolerans içindeydi. Ayrı oturumda çalışan inceleyici yine de
`REVISE` (düzeltilmeli) kararı verdi, çünkü beş istasyon işlevi eksikti ve şartnamede bunları sınayan satır yoktu:

| Bulgu no | İkinci revizyonda (r2) | Altıncı revizyonda (r6) |
|---|---|---|
| RV1-01 | Robot parçayı bırakırken tabla tam kilitli değildi, yuva ağzında pah yoktu | Yaylı mandal konik yuvaya oturuyor, yuva ağzı 1,05 mm sapmayı yakalıyor |
| RV1-02 | Burç yüksekliğini ölçen prob, burç eksik olsa da aynı değeri gösteriyordu | Burç yoksa ibre 2,00 mm aşağıda kalıyor |
| RV1-03 | Merkezleme pilotu parçaya basmıyordu | Yaylı halka parçaya basıyor, yayı 1,00 mm sıkışıyor |
| RV1-04 | Burç, zımba gelmeden desteksiz düşüyordu | Burç 5 mm kılavuzuyla deliğe giriyor |
| RV1-05 | Bronz burç için 1500 N pres yetmiyordu | Burç POM-C (asetal plastik) oldu, gereken en büyük kuvvet hesapla 1371 N |

Şartname 48 ölçüye çıktı. Model r6'da iki bağımsız ölçümden geçti ve `APPROVED` (onay) aldı.
İlk incelemenin 12 bulgusu kapandı. Son incelemede dört küçük bulgu çıktı, biri parça listesinde giderildi, üçü açık.

## Ajanlar ne yaptı

Şartnameyi ve modeli ana oturum hazırladı. Ölçüm, tasarım incelemesi ve çıktı kontrolü ayrı oturumlarda yapıldı.

| Sıra | Rol | Çıktı |
|---|---|---|
| 1 | [spec-writer](../../agents/spec-writer.md) | [DESIGN_SPEC.md](DESIGN_SPEC.md): 15 gereksinim, 48 ölçü satırı |
| 2 | [cad-modeler](../../agents/cad-modeler.md) | [r6 modeli](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/main/yayinlar/2026-12-22-opus-56-cad/otomasyon/opus56-mechanical-automation-r6.sc) ve [model günlüğü](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/main/yayinlar/2026-12-22-opus-56-cad/otomasyon/MODEL_LOG.md) |
| 3 | [verifier](../../agents/verifier.md) | [VERIFY_R6.md](VERIFY_R6.md) ve [ham ölçümler](measured-r6.json) |
| 4 | [design-reviewer](../../agents/design-reviewer.md) | [1. tur: REVISE](REVIEW_R1.md), [2. tur: APPROVED](REVIEW_R2.md) |
| 5 | [output-reviewer](../../agents/output-reviewer.md) | [STEP ve görünüm kontrolü](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/main/yayinlar/2026-12-22-opus-56-cad/otomasyon/OUTPUT_REVIEW_R6.md) |

Kendi işinizde aynı yolu izlemek için [iş akışını](../../shared/workflow.md) açın.
Bu klasördeki kayıtlar işin özgün belgeleridir, sonradan düzenlenmedi. İçlerinde adı geçen r6 dosyaları, raporlar ve
görünümler [hub klasöründedir](https://github.com/TurkisiEngineering/turkisi-cad-hub/tree/main/yayinlar/2026-12-22-opus-56-cad/otomasyon).
Özgün istek metni (`REQUEST.md`) ve ara revizyonların dosyaları yayımlanmadı.
İnceleyici ilk raporunun iki cümlesini sonradan düzeltti, karar ve bulgular aynı kaldı:
[son metin](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/main/yayinlar/2026-12-22-opus-56-cad/otomasyon/raporlar/r2/REVIEW_R1_inceleyicinin_son_hali.md).

## Makine

![Muhafazası gizlenmiş makine: pres, döner tabla, robot, parça magazini ve oluk](images/stations.jpg)

| Büyüklük | Değer | Dayanak |
|---|---|---|
| Zarf | 630 x 580 x 690 mm | CAD ölçümü |
| Kütle, iş parçaları hariç | 192,2 kg | CAD, atanan malzemelerle |
| Gövde | 711. Başlangıç konumunda 683'ü görünür, 28'i gizli gösterim kopyasıdır | CAD ölçümü |
| Çevrim | 2 s, dakikada 30 parça | Tasarım değeri |
| Robot | 90° dönüş, 50 mm kaldırma | CAD ölçümü |
| Pres | 1500 N, 35 mm strok | Kuvvet tasarım değeri, strok CAD ölçümü |
| Çakışma taraması, ilk tur | 180 konum, 2 mm³ üstünde izinsiz çakışma yok | CAD ölçümü, 2° adım. Ara konumlar taranmadı |
| Tepe ana mil torku | 61 N·m | Analitik hesap |

| Motordan tablaya güç hattı | Robot ve döner tabla |
|---|---|
| ![Motor, kayış, dişli, kam mili ve Cenevre çarkı](images/drivetrain.jpg) | ![Robot kolu parçayı tablaya bırakıyor](images/robot.jpg) |

## Neyi kanıtlamıyor

- Prototip yok. Titreşim, darbe ve sonlu elemanlar analizi yapılmadı. Kuvvet, tork ve yay sonuçları hesaptır.
- Tabla Cenevre yasasına bağlı bir eklemle döner. Pim ile yarık arasındaki temas çözülmez, çakışma taramasıyla denetlendi.
- STEP dosyası yalnız SolidCraft'ta yeniden açıldı.
- Pres koruması açılır ve burç basılmadan kalırsa, S5'teki probun yayı 1,0 ile 2,6 mm erken kapanıyor. Öteki açık konular
  [eksikler listesinde](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/main/yayinlar/2026-12-22-opus-56-cad/otomasyon/raporlar/EKSIKLER.md).

Görseller r6 modelinin geometrisinden Blender Cycles ile üretildi. Hareketli görüntüdeki konumlar CAD montajından 3°
aralıklarla okundu, aradakiler hesaplandı.
Görüntü bir çevrimi 4,5 saniyede gösterir, yani 2 saniyelik tasarım çevriminden yavaştır.
Patlatılmış görüntüdeki ayrılma mesafeleri sunum için seçildi.
Güç hattı görselinde gövde, istasyonlar, iş parçaları, kam kollarının mil ve ayaklarıyla tamamı ve yaylar gizlendi.
Burç görsellerde CAD dosyasındaki eski malzeme kaydıyla, bronz olarak görünüyor. Işık ve yüzey görünümü sunum içindir, ölçü kanıtı değildir.
Kaynak model 22 MB, STEP 27 MB olduğu için bu dosyalar hub deposunda durur.
