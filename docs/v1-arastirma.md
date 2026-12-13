# CAD işlerinde bağımsız inceleme · v1 tasarım kararları

Modelleyici geometriyi kurar. Doğrulayıcı şartnamedeki her ölçüyü sınar. Bağımsız inceleyici
ilk isteğe geri döner ve bu ölçülerin hangi hatayı kaçırabileceğini araştırır. Son dosyayı isteyen bir
işte başka bir kontrol daha gerekir. Doğru bir modelden yanlış bir PDF veya yanlış birimle STEP çıkabilir.

## v0 incelemesi

[v0 kaynaklarında](https://github.com/TurkisiEngineering/turkisi-cad-agent/tree/v0) yedi rol ve
bir inceleme tarifi zaten vardı. Aşağıdaki kararlar teslim zincirindeki boşlukları kapatmak için alındı.

| Gözlenen durum | v1 kararı | Nasıl sınanır |
|---|---|---|
| Yönlendirici küçük düzenlemeyi modelleme ve ölçümle bitirebiliyordu. | Tek bir özellik değişse de `edit` rotası tam doğrulama ve bağımsız inceleme ister. | `verify` sonrasında `check` teslimi açmamalı. |
| Bir ajan sırayla tüm rolleri alabiliyordu. | Üretim, doğrulama ve inceleme oturumlarını ayır. Araç bağımsızlığı desteklemiyorsa insan incelemesi bekleyen taslak ver. | Aynı oturumu başka rolle yeniden kaydetmeyi dene. |
| Taramadan model kurarken şartnameyi ve modeli aynı yorum besleyebiliyordu. | Kaynak analizini ayrı yap. İnceleyici ham veriye dönüp ayrıca sapmayı kontrol eder. | Geometri testleri geçse bile eksik veya açık sapma raporu teslimi durdurmalı. |
| Dosya adları revizyon ve inceleme turu arasında tek başına bağ kurmuyordu. | Model, kaynak, ölçüm, inceleme ve istenen dosyaları SHA-256 ile kaydet. | Onaydan sonra model veya çıktı değişince `check` reddetmeli. |
| Bir değer yanlışlıkla ikinci kez yazıldığında JSON okuyucusu sonuncuyu alabiliyordu. | Yinelenen kimlikleri, sayı kaybını ve hatalı tablo satırlarını reddet. | Olumlu kayıt yanında kasıtlı bozulmuş örnekleri de çalıştır. |

## Kanıtlar ve sınırları

### Hangi geri bildirim işe yarıyor?

[CADReview, ACL 2025](https://aclanthology.org/2025.acl-long.489/) CAD programındaki hatanın
türünü ve konumunu belirleme ile düzeltme işlerini inceliyor. [Makalenin 5.3 bölümü](https://aclanthology.org/2025.acl-long.489.pdf)
yanlış hedef gösteren geri bildirimin düzeltmeyi kötüleştirebildiğini gösteriyor. Bu yüzden inceleme
raporu özellik, konum, ölçülen değer, yöntem ve tekrar testi içerir. Sonraki turda aynı bulgu kimliğiyle
kapanış aranır. Makalenin OpenSCAD görevlerindeki sonuçları her CAD sistemine doğrudan genellenemez.

[CADSmith, 2026 ön baskısı, Şekil 6](https://arxiv.org/html/2603.26512v1) çekirdek ölçümleriyle
bağımsız görsel değerlendirmeyi birleştiriyor. Hacimsel örtüşmesi 0,985 olan bir örnekte bağlantı
boşlukları hem testlerden hem görsel değerlendirmeden kaçmış. Geçerli katı sayısını, kritik kesitleri,
bağlantıları ve parça işlevini ayrıca kontrol ediyoruz. Makaledeki toplam iyileşme birden fazla bileşeni
kapsar. Tek başına inceleyici eklemenin beklenen kazancı olarak kullanılamaz.

[CADTests](https://arxiv.org/abs/2605.07807) metindeki gereksinimlerden yürütülebilir testler üretmeyi
araştırıyor. [İlk sürümdeki yöntem](https://arxiv.org/html/2605.07807v1) kasıtlı hatalar içeren örneklerden de
yararlanıyor. Depodaki [kaydırılmış delik deneyi](../tests/cad-build123d/shifted-hole.md) aynı şartnameyi
doğru ve kusurlu iki geometriye uyguluyor. Testin kusurlu örneği reddetmesi, yalnız kolay örneği
geçirmesinden daha fazla bilgi sağlıyor.

### Şartname ile kaynak birbirini nasıl denetler?

[ProCAD, 2026 ön baskısı](https://arxiv.org/html/2602.03045v1) belirsiz veya çelişkili girdilerde
modelleme öncesi hedefli soruları inceliyor. Deneylerde benzetimli kullanıcılar da kullanılmış.
İşi etkileyen eksik ölçüyü, birimi ve kabul sınırını soru olarak kaydediyoruz. Sırf form dolsun diye
üretim yöntemi sormuyoruz. Önceden belirtilmiş bir ölçüyü tekrar sormak da gereksizdir.

[Point2CAD, CVPR 2024, Tablo 5](https://openaccess.thecvf.com/content/CVPR2024/papers/Liu_Point2CAD_Reverse_Engineering_CAD_Models_from_3D_Point_Clouds_CVPR_2024_paper.pdf#page=8)
yüzey, kenar ve köşe uyumunu ayrı değerlendiriyor. Bir yüzey ortalaması küçük bir işlevsel özelliği
gizleyebilir. Bu projede kabul çerçevesini, ölçülen bölgeleri ve istisnaları önce sabitliyoruz.
Tarama varsa iki yönlü mesafeye, çizim veya fotoğraf varsa bağımsız kontrol ölçülerine bakıyoruz.
Kabul bandını çalışmadan ödünç almıyoruz.

[CADAgentBench, 2026 ön baskısı, hata analizi](https://arxiv.org/html/2612.06015v1) teknik resimden model
kurarken ölçüyü yanlış özelliğe bağlamayı yaygın bir hata olarak bildiriyor. İnceleyici özgün çizimde
ok uçlarını, referans yüzlerini ve yansımayı yeniden kontrol eder. Yeni bir ön baskının tek başına
üretim yeterliliğini gösteremeyeceğini dikkate alıyoruz.

### Ajan sayısı ve bilgi erişimi

[Building effective agents](https://www.anthropic.com/research/building-effective-agents) göreve göre
yönlendirme ve ölçülebilir geri bildirimle düzeltme döngülerini açıklıyor.
[Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)
kod, model ve uzman değerlendirmelerinin farklı güçlü yanlarını tartışıyor. Bunlar endüstri deneyimi
aktaran yazılar. [Öz düzeltme araştırması](https://arxiv.org/abs/2310.01798) dış geri bildirim almadan
yeniden düşünmenin muhakeme görevlerindeki sınırlarını inceliyor. Bu çalışma CAD için bir başarı oranı
vermiyor. Bizim seçimimiz, kuralları kodla sınamak ve yoruma açık kısmı ayrı bir inceleyiciye vermek.
Üç tur sınırı v0'dan kalan bir proje kararıdır. Kaynaklar bu sayının en iyi değer olduğunu göstermiyor.

[RAGAs, EACL 2024](https://aclanthology.org/2024.eacl-demo.16/) erişilen bağlamın ilgisini ve yanıtın
kaynağa sadakatini ayrı değerlendiriyor. Mevcut kart dizininde şu iki soruyu ayrı tutuyoruz.

1. Bu kart doğru süreç, malzeme ve ölçü aralığına mı ait?
2. Kullanılan değer gerçekten ilgili "Sayılar" satırında aynı birim ve kaynakla bulunuyor mu?
   Hangi R veya D kimliğiyle, hangi CAD ölçümüyle kontrol edildi?

Bu sürüm mevcut dizini kullanır. Yeni bir vektör veritabanı veya harici servis gerektirmez. Kart
seçiminin ve kaynağın mühendislik açısından geçerliliğini inceleyici denetler.

## Sonuçları nasıl karşılaştıracağız?

1. [Aynı örnekleri](../tests/README.md) v0 ve v1 için ayrı, temiz iş klasörlerinde aynı CAD sürümü,
   model ve görev bütçesiyle çalıştır. Her görev için kabul ölçütlerini ve kasıtlı hataları önceden yaz.
2. Doğru modele ret, kusurlu modele onay, eksik kanıtla teslim, ilk denemede başarı, revizyon sayısı
   ve toplam süreyi görev türüne göre ayrı raporla. Pay ve paydayı birlikte göster. Tekrarlı denemelerde
   her koşuyu sakla. Engellenen işlerin hangi bilgi veya araç eksikliği yüzünden durduğunu ayır.
3. Bir uzmana sürüm etiketini gizleyerek ölçüleri ve kusurları yeniden kontrol ettir. Ajanın kendi
   kararını başarı etiketi olarak kullanma. Özellikle yanlış onay oranını ve fazladan harcanan süreyi karşılaştır.
4. Kaçan her yeni hatayı mümkünse küçük bir olumsuz teste dönüştür.

v1 için [yazılım testleri](../tests/test_workflow.py) devirleri sınar. Gerçek CAD'de delik konumu
deneyi ve [iki oturumlu STEP ölçümü](../tests/README.md) yapıldı. Bu kanıtlardan genel kalite
artış yüzdesi çıkarılamaz.
