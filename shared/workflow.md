# CAD teslim akışı · v2

Ana ajan koordinatördür. Görevi seçer, bağımsız oturumları başlatır, her devirde kanıtları kaydeder ve
sonuçları kullanıcıya iletir. [Roller](../agents/README.md) ve [rapor biçimi](output-format.md) bütün araçlarda ortaktır.
Komutlar depo kökünde Python 3.11 veya üzeriyle çalışır.

## 1. İsteğe göre rota seç

| Kullanıcının amacı | `--task` | Zorunlu aşamalar |
|---|---|---|
| Yeni tasarım | `model` | spec → model → verify → review |
| Hazır CAD'de değişiklik, tek ölçü bile olsa | `edit` | spec → model → verify → review |
| Fotoğraf, tarama, ölçü, teknik resim veya aktarılmış geometriden yeniden kurma | `reverse` | intake → spec → model → verify → review ve kaynak sapması |
| Var olan tasarıma onay veya bu modelden teknik resim | `review` | spec → verify → review |
| Geometriyi değiştirmeden ölçüm, DFM raporu, STEP, görsel veya animasyon | `existing` | istenen çıktılar → output-review |

Birleşik isteklerde geometriyi üreten rota önceliklidir. Çıktıları aynı işe ekle. Üretim yöntemiyle
birlikte uygunluk isteniyorsa `dfm` ekle. `measure` yalnız `existing` içindir. Diğer rotalar zaten modelin
tamamını ölçer. Teknik resme `drawing` ekle, `existing` kullanma. Her çıktı kümesi bir `output-review`
ile biter. Tasarım incelemesinin kendi kesitleri teslim görseli talebi sayılmaz.

```sh
python tools/workflow.py plan --task edit
python tools/workflow.py plan --task reverse --outputs step drawing
python tools/workflow.py plan --task existing --outputs measure views
python tools/workflow.py plan --task existing --outputs render animation
```

Standart CAD görünüşleri ve kesitleri için `views` seç. Yalnız ürün renderı (`render`) veya hareketli
sunum (`animation`) istenirse [Blender dizinini](../blender/INDEX.md) aç. Bu kodlar çıktı türleridir.
Bir CAD işinde `--program` kaynak CAD programını belirtmeye devam eder. Yalnız sunum için verilmiş
hazır STEP, STP, GLB veya STL dosyasında `--task existing --program blender` seçilebilir. Bu yol
yalnız `render` ve `animation` kodlarını kabul eder.

Sadece açıklama, kurulum veya şartname taslağı istendiğinde CAD teslimi açma. Desteklenmeyen bir
çıktıyı başka bir kodla kaydetme. Böyle bir dosyayı kapsamı belirtilmiş taslak olarak bildir.

## 2. İşi aç

1. Programı belirle. [Yönlendirici](../skills/using-cad-agent/SKILL.md) ile yalnız uygun programı yükle.
   İş bir programdan diğerine geçiyorsa hedefi de kontrol et ve `step-exchange` kullan.
2. Yeni iş klasöründe `REQUEST.md` içine özgün kullanıcı isteğini, netleştirilen koşulları ve teslim
   listesini kaydet. Gizli bilgi ve kişisel yolları çıkar. Dış dosyaları `girdi/` altına kopyala.
   `edit` ve `reverse` için özgün girdi zorunludur. Yazılı ölçüler varsa ölçüm kaydını burada koru.
3. `existing` ve `review` için modelin çalışma kopyası iş klasöründe başlangıçta bulunmalıdır.
   Diğer rotalarda `--model` üretilecek revizyonun dosya adıdır. İlk kayıt için önceki işin
   `WORKFLOW.json` ve inceleme raporlarını kopyalama. v0 çıktılarını kaynak olarak koru.
4. Kapsamı kullanıcıyla uyuştur. `init` isteği ve girdileri sabitler. Bu aşamadan sonra gelen
   açıklamaları şartnamenin değişiklik geçmişine yaz. Kapsam veya özgün kaynak değişirse yeni iş aç.

```sh
python tools/workflow.py init out/braket --task model --program build123d --model braket-r1.py --outputs step
```

## 3. Görevi ver, kanıtı kaydet

`init` ve her başarılı `record` sıradaki aşamayı ve rolü gösterir. Yalnız o rolün girdilerini ve dosya
yollarını ilgili oturuma ilet. Rolün tam talimatını [ajanlar](../agents/README.md) dizininden al.
Aşağıdaki örnekte her komut, ilgili kişi veya ajan çalışmasını bitirdikten sonra ayrı ayrı çalıştırılır.
Yer tutucuları uygulamanın gerçek oturum kimlikleriyle değiştir.

```sh
python tools/workflow.py record out/braket spec --actor "<şartname-oturumu>"
python tools/workflow.py record out/braket model --actor "<modelleme-oturumu>"
python tools/workflow.py record out/braket verify --actor "<doğrulama-oturumu>"
python tools/workflow.py record out/braket review --actor "<tasarım-inceleme-oturumu>"
python tools/workflow.py record out/braket step --actor "<aktarım-oturumu>"
python tools/workflow.py record out/braket output-review --actor "<çıktı-inceleme-oturumu>"
python tools/workflow.py check out/braket
```

- **Bağımsızlık.** Üreten, ölçen ve tasarımı inceleyen üç ayrı oturumdur. Üretici inceleyici rolüne
  geçemez. Çıktı kümesini inceleyen, kümedeki hiçbir dosyayı üretmemiş olmalıdır. Alt ajan yoksa
  bağımsız insanın kendi ölçümleri ve inceleme kaydı gerekir. İnceleyen yoksa sonucu taslakta bırak.
  Model adının farklı olması gerekmez. Oturum kimliği üretilmez veya rol adıyla değiştirilmez.
- **Dosyalar.** Aynı CAD belgesini eşzamanlı değiştirme. Ölçüm ve inceleme sırasında yeni belge veya
  ayrı kopya kullan. Aynı dosyaya iki ajan yazmasın. `WORKFLOW.json` dosyasını elle düzenleme.
  Her kayıtta dosyaların SHA-256 özetleri tutulur. `check` dosyaları yeniden okuyarak devir sırasını,
  kimlik ayrımını, ölçüm karşılaştırmasını ve kanıtları kontrol eder.
- **Şartname.** [Şablonu](../skills/design-spec/references/design-spec-template.md) kullan. R tablosunda
  her gereksinim bir kontrolle eşleşir. Açık kritik Q, eksik tolerans veya eksik V0..V5 ile ilerleme.
  X, Y ve Z sınırlarını ayrı aralıklar olarak yaz. Her ölçü için kaynağı kaydet.
- **Doğrulama.** Her D/V satırına bir `value` (sayı veya iki uçlu dizi) ve bir `how` (gerçek yöntem)
  kaydı gerekir. `measured-r<n>.json` dosyasını [karşılaştırıcıya](../skills/cad-verify/scripts/verify_table.py)
  ver. Ürettiği tablo ve özet aynen `VERIFY_R<n>.md` içinde bulunmalıdır.
- **İnceleme.** Bağımsız ölçüm dosyası `rechecked-r<n>.json` aynı şemayı kullanır. Önceki sonuçlarla
  fark varsa her kimliğin açıklamasını yaz. `REVIEW_R<tur>.md` içinde her R kimliği için ayrı bölüm,
  bir karşı test ve önceki bulgular için `RV1-01 kapandı` biçiminde kayıt ve kanıt gerekir.
  `views/` altında aynı revizyonun
  `-izo.png` ve `-kesit-x...`, `-kesit-y...`, `-kesit-z...` PNG dosyalarını koru.
  `reverse` için ayrıca [sapma denetimi](../skills/reverse-engineering/SKILL.md) zorunludur.
- **Teslim dosyaları.** [Çıktı inceleyicisi](../agents/output-reviewer.md) dosyaları açar ve
  `OUTPUT_REVIEW_R<n>.md` içinde her istenen kod için ayrı kanıt yazar. Örneğin `## step`
  altında yeniden içe aldığı dosyayı ve kontrol ettiği geometriyi açıklar.
  [STEP tablosunda](../skills/step-exchange/SKILL.md) kaynak ve hedef ölçümlerini tam hassasiyetle yaz.
  Her satırın aktarım toleransı ile iki uçlu sınırların ikisi de kontrol edilir.
  `existing` rotasında ölçüm raporu bir kusuru veya belirtilmemiş toleransı bildirebilir.
  `measure` tablosuna ölçümü tam hassasiyetle yaz. Nominal veya tolerans yoksa sonuç `AÇIK` kalır.
  Bu durumda onay yalnız raporun doğruluğu içindir.

### İsteğe bağlı stüdyo çıktıları

`renderer` iş klasöründeki STEP, STP, GLB veya STL modeli doğrudan kullanır. Diğer biçimlerde aynı
modelden iş klasörüne aynı ad ve revizyonla bir sunum kopyası çıkarır. Örneğin `braket-r1.py` için
`braket-r1.step` kullanılabilir. Kopyanın modelle eşleşmesini bağımsız inceleyici ayrıca kontrol eder.

| Kod | Çekim ayarı | İş klasöründeki teslim dosyası |
|---|---|---|
| `render` | `still` | `render/still.png` |
| `animation` | `animation` | `render/animation.mp4` |
| İkisi | `both` | Tek çalıştırmada iki dosya |

Her üç durumda `render/manifest.json` ve `render/scene.blend` de gereklidir. İki çıktı birlikte
istenirse önce `record ... render`, sonra `record ... animation` çalıştır. İkisini aynı oturum ürettiyse
iki kayıtta da o oturumun kimliğini kullan. Bağımsız inceleyici tek raporda her çıktı için ayrı
bölüm yazar. Dosya başlığı, çekim ayarı ve SHA-256 kontrolleri görsel incelemenin yerini tutmaz.

## 4. Karara göre ilerle

| Durum | Eylem |
|---|---|
| Sıradaki rol | O rolü çalıştır. Önceki aşamaları atlama. |
| `BLOCKED` | Sorunlu girdiyi veya eksik kanıtı düzelt. Henüz kaydedilmemiş raporu aynı aşamada tamamla. |
| `KALDI` | Geometri hatası için yeni revizyona geç. Başarısız doğrulama tasarım inceleme turu tüketmez. |
| `REVISE` | İnceleyicinin bulgulu ret raporunu `record ... review` ile kaydet. Yeni revizyonda tekrar ölç ve incelet. |
| `ESCALATE` | Üçüncü ret sonrası dur. Açık bulguları, denenmiş çözümleri ve seçenekleri kullanıcıya ilet. |
| `READY` | Son bir `check` çalıştır. Yalnız kayıtlı revizyon ve kapsam için teslim kararı ver. |

Kayıtlı dosyaları değiştirmeden **önce** aşağıdaki komutlardan uygun olanını çalıştır.
Eski modeli, incelemeleri ve ölçümleri koru. Sabit adlı raporların önceki kopyalarını arşivle.

```sh
python tools/workflow.py revise out/braket --model braket-r2.py
python tools/workflow.py redo-outputs out/braket
```

- Geometri değişiyorsa `revise` yeni bir tasarım döngüsü başlatır. Şartnameyi ve varsa kaynak analizini
  yeniden denet. Mevcut modelin salt okunur incelemesinde değişiklik gerekiyorsa ayrı `edit` işi aç.
- Yalnız çıktı düzeliyorsa `redo-outputs` kayıtlı çıktı adımlarını ve bunların incelemesini sıfırlar.
  Tasarım onayı korunur. Önceki çıktı inceleme raporunu iş klasöründe ayrı bir arşive taşı.
  Stüdyo işi için eski `render/` dizinini de arşivle. Dosyaları tekrar üretip kaydet.
  Yeni çıktı incelemesini ancak son üretici kaydından sonra yazdır.
- Değişmiş bir kayıtla karşılaşırsan önce özgün, kayıtlı sürümü geri bul. Bulamıyorsan işi yeni klasörde
  yeniden doğrulat. Dosya özeti değişen modeli eski onayla teslim etme.
- `check` için çıkış kodu 0 yalnız `READY`, 1 açık aşama veya ret, 2 geçersiz girdi veya kanıt demektir.
  Diğer komutlarda 0 yalnız komutun çalıştığını gösterir. Taslak veya eksik rapor paylaşırken sınırlamayı belirt.

## Güven sınırı

Araç ajanları kendisi başlatmaz. CAD'i açmaz, ölçüm üretmez, rapor metninin doğru olduğunu veya gerçek
oturum kimliğini ispatlamaz. Yerel dosyalara yazabilen biri kayıtları değiştirebilir. Koordinatör, ajanın
kimliğini ve yaptığı araç çağrılarını uygulamada kontrol eder. Üretim kararı için gereken uzman denetimini
ve deneyleri ayrıca planla. Yazılım testleri CAD işini onaylamaz.
