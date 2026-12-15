---
name: using-cad-agent
description: Route CAD deliverables by intent, selected program, geometry changes and requested outputs. Use for new models, edits, reverse engineering, design approval and work on existing CAD even if the program is already named. Coordinate independent reviewers and check the delivery gate.
status: draft
---

# using-cad-agent

Amaç: Bir CAD işine doğru programla, doğru dosyalarla ve doğru sırayla başlamak.

## Ne zaman kullanılır

- Kullanıcı bir CAD işi istediğinde, programı belirtmiş olsa da.
- Bir oturumun başında, hangi skill'lerin yükleneceği belli değilken.
- İş bir programdan başka bir programa geçtiğinde (o zaman `step-exchange` de yüklenir).

## Girdi

- Kullanıcının isteği (metin, varsa çizim, foto, ölçü, STEP/STL dosyası).
- `AGENTS.md` içindeki yönlendirme tablosu.
- Seçilen programın `programs/<program>/PROGRAM.md` ve `programs/<program>/mcp.json` dosyaları.

## Adımlar

### 1. Programı belirle

1. İstekte program adı geçiyor mu bak. Eşleştirme `AGENTS.md` yönlendirme tablosuna göre:

| İstekte geçen | Program | Skill |
|---|---|---|
| SolidCraft | `solidcraft` | `cad-solidcraft` |
| build123d, Python CAD, "Python ile parça", kodla CAD | `build123d` | `cad-build123d` |
| FreeCAD | `freecad` | `cad-freecad` |
| Fusion 360, Fusion, Autodesk Fusion | `fusion360` | `cad-fusion360` |

2. Ad geçmiyorsa ipucu ara: dosya uzantısı (programın kendi model dosyası), kullanıcının daha önce bu oturumda
   kullandığı program, açık olan MCP sunucusu. İpucu tek bir programı gösteriyorsa onu seç ve kullanıcıya söyle:
   "FreeCAD dosyası verdiğin için FreeCAD ile çalışıyorum."
3. **Yalnız ortak biçimde dosya (STEP) varsa ve geometri değişmeyecekse** (`existing` ya da `review` rotası:
   ölçüm, teknik resim, onay, görsel), program sormadan seç; çünkü bu işte program yalnız ölçüm ve çıktı aracıdır.
   Sıra şöyle:
   1. `python skills/step-exchange/scripts/step_header.py <dosya>` ile başlıktaki kaynak sistemi oku. Bu sistem
      tablodaki bir programsa ve `programs/<program>/mcp.json` durumu `active` ise onu seç.
   2. Değilse STEP'i içe alabilen `active` programlardan adı alfabede ilk olanı seç (`programs/` klasör adı;
      içe alma yolu `programs/<program>/PROGRAM.md` ve `verify.md` içinde). Böylece her ajan aynı seçimi yapar.
   3. Seçimi ve nedenini kullanıcıya tek satırla söyle: "STEP başlığı build123d gösteriyor, ölçümü build123d
      ile yapıyorum." Kullanıcı başka program isterse onunla devam et.
   Geometri değişecekse (`edit`, `reverse`, `model`) bu adımı kullanma: program kullanıcının çalışma dosyasını
   belirler, 4. adıma geç.
4. İpucu yoksa ya da birden fazla programı gösteriyorsa **sor**, tahmin etme. Soru kısa olsun:
   "Hangi programla çalışalım: SolidCraft, build123d, FreeCAD, Fusion 360?"
5. İstenen program tabloda yoksa söyle: bu hub'da o programın adaptörü yok. Yeni program ekleme yolu
   `programs/README.md` içindedir; uydurma bir adaptörle çalışma.

### 2. Yalnız o programı yükle

1. `programs/<program>/PROGRAM.md` oku: `route`, `units`, `status`, birincil kaynaklar.
2. `skills/cad-<program>/SKILL.md` yükle. Başka programların skill'lerini, kartlarını, sunucularını yükleme.
3. `programs/<program>/mcp.json` oku:
   - `"status": "active"` ise MCP sunucusunu kullan.
   - `"status": "stub"` ise sunucu bu depoda test edilmemiştir. Kullanıcıya söyle. `route` içinde `python` varsa
     betik yoluyla devam edilebilir; değilse kullanıcıyla nasıl ilerleneceğini konuş. Sunucuyu kendin etkinleştirme.
4. Birim ve eksen: `shared/units-and-axes.md`, farklıysa `programs/<program>/conventions.md`.

### 3. Taslak dosyaları dürüstçe bildir

Okuduğun her dosyanın frontmatter'ındaki `status` değerine bak:

- `stub` ya da gövdede "Bu dosya yayında birlikte doldurulacak" yazıyorsa: kullanıcıya bir satırla söyle
  ("`programs/fusion360/verify.md` henüz stub, ölçüm yolu tanımlı değil."). İçeriğini, sayılarını, kurulum
  adımlarını uydurma.
- `draft`: kullanılabilir ama yayında test edilmemiş olabilir; ilk kullanımda sonucu ölçerek doğrula.
- `reviewed`: kullan.

Eksik dosya işin bir adımını engelliyorsa (ör. ölçüm yolu yok) o adımı `ÖLÇÜLEMEDİ` diye işaretle, işi durdurma.

### 4. İsteği göreve ve teslim dosyalarına ayır

Ana ajan koordinatördür. `shared/workflow.md` ve `agents/README.md` dosyalarını oku.
Kullanıcının amacına göre tek ana rota seç. İstenen ek çıktıları aynı plana ekle.

- Var olan parçayı ölçü, teknik resim, fotoğraf veya taramadan yeniden kurmak için `reverse` seç.
- Hazır CAD'de tek delik bile değişecekse `edit`, yeni tasarımda `model` seç.
- Mevcut tasarıma onay istenirse veya ondan teknik resim üretilecekse `review` seç.
- Geometriye dokunmadan ölçüm, DFM, STEP veya görsel için `existing` seç.
- Bir dosya türü tek başına niyeti belirlemez. STEP'i ölçmek ve STEP'ten yeni parametrik model kurmak
  farklı işlerdir. İstenen işlem belirsizse yalnız kararı değiştirecek bilgiyi sor.

### 5. Devirleri kaydet ve teslimi kontrol et

1. `python tools/workflow.py plan` ile sırayı kontrol et. Özgün isteği ve girdileri kaydet, `init` çalıştır.
2. Sıradaki rolü gerçek ajan oturumuna ver. Paylaşılan CAD belgesine aynı anda iki ajan yazmasın.
   İnceleyene önce özgün istek, şartname ve model ver. Önceki sonuçları kendi ölçümünden sonra açsın.
3. Her devirde `record` çalıştır. Eksik kanıtı üreticisine geri gönder. Bağımsız inceleme yapılamıyorsa
   taslak ve eksikleri sun. Aynı ajana farklı rol adları vererek onay oluşturma.
4. Her geometri düzeltmesinde `revise` ile yeni revizyona geç. Üçüncü tasarım incelemesi de başarısızsa
   kullanıcıya açık bulguları ve seçenekleri bildir. Yalnız teslim dosyası hatalıysa `redo-outputs` kullan.
5. `check` sıfır koduyla `READY` döndüğünde yalnız denetlenen kapsamı teslim et.

## Doğrulama

Kullanıcıya ilk modelleme adımından önce şunları söylemiş olmalısın:

1. Seçilen program ve neden seçildiği (kullanıcı adını verdi ya da ipucu).
2. MCP sunucusunun durumu (`active` / `stub`) ve çalışma yolu (MCP, betik).
3. Okuduğun dosyalar arasında stub olanlar.
4. İş klasörünün yolu.

Dur koşulu: program belirlenemiyorsa ve kullanıcı cevap vermediyse modellemeye başlama.

## Tuzaklar

- Program adını geçen birini tek kelimeden tahmin etmek ("Fusion" bazen başka bir şeyi kastedebilir): emin değilsen sor.
- Bütün `cad-*` skill'lerini "belki lazım olur" diye yüklemek. Yasak: yalnız bir program.
- `stub` bir MCP sunucusunu ayar dosyasına elle eklemek. Ayar dosyaları üretilir (`AGENTS.md`, kural 4 ve 6).
- Stub bir dosyanın boş bölümünü genel bilgiyle doldurup kullanıcıya gerçek kural gibi sunmak.

## İlgili bilgi kartları

Bu skill kart açmaz. Kart seçimi işin konusuna göre `design-spec` ve `dfm-review` içinde, `knowledge/INDEX.md`
üzerinden yapılır.
