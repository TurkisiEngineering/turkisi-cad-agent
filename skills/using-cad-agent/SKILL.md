---
name: using-cad-agent
description: Bootstrap router for this CAD hub. Identifies which CAD program the user means (SolidCraft, build123d, FreeCAD, Fusion 360), loads only that program's skill, program card and MCP server, reports stub files honestly, and runs the default pipeline design-spec, model, cad-verify, design-review, dfm-review, outputs. Use when a CAD task starts, when the program is unclear, or when the user says CAD, model, parça, tasarım, modelle or çizim without naming a program.
status: draft
---

# using-cad-agent

Amaç: Bir CAD işine doğru programla, doğru dosyalarla ve doğru sırayla başlamak.

## Ne zaman kullanılır

- Kullanıcı bir CAD işi istediğinde ve program henüz belirlenmediğinde.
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
3. İpucu yoksa ya da birden fazla programı gösteriyorsa **sor**, tahmin etme. Soru kısa olsun:
   "Hangi programla çalışalım: SolidCraft, build123d, FreeCAD, Fusion 360?"
4. İstenen program tabloda yoksa söyle: bu hub'da o programın adaptörü yok. Yeni program ekleme yolu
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

### 4. Varsayılan iş akışı

Yeni parça için sıra şudur. Her adımın çıktısı iş klasörüne (`out/<parca-adi>/`) yazılır; biçim
`shared/output-format.md`.

| Sıra | Adım | Skill / rol | Çıktı |
|---|---|---|---|
| 1 | şartname | `design-spec` · spec-writer | `DESIGN_SPEC.md` |
| 2 | model | `cad-<program>` · cad-modeler | model dosyası, `MODEL_LOG.md` |
| 3 | ölçüm | `cad-verify` · verifier | `VERIFY_R<n>.md` |
| 4 | inceleme | `design-review` · design-reviewer | `REVIEW_R<n>.md` |
| 5 | üretilebilirlik | `dfm-review` · dfm-reviewer | `DFM_REVIEW.md` |
| 6 | çıktılar | `step-exchange`, `render-views`, `technical-drawing` | STEP, görseller, PDF |

- 3 numaralı adımda `KALDI` satırı varsa 2'ye dön. 4 numaralı adım `REVISE` derse 2'ye dön; en çok 3 tur,
  sonra kullanıcıya dön.
- Küçük işlerde (tek bir delik ekle, bir ölçüyü değiştir) şartname yeniden yazılmaz: değişiklik `DESIGN_SPEC.md`
  içine bir satır olarak eklenir, sonra 2 ve 3 yapılır.
- Kullanıcı yalnız bir adımı istiyorsa (ör. "bu STEP'i ölç") yalnız o adımın skill'i kullanılır.
- Alt ajan çalıştırabilen araçlarda roller `agents/` altındaki tanımlarla ayrı ajanlara verilebilir; çalıştıramıyorsa
  aynı ajan sırayla her rolün skill'ini uygular. Her iki durumda da devir dosyalarla yapılır.

### 5. Özel durumlar

- Model iki program arasında taşınacaksa: `step-exchange` ve iki programın skill'i.
- Girdi bir tarama, mesh ya da fiziksel parça ise: `reverse-engineering`.
- Yalnız görsel ya da teknik resim istendiyse: `render-views` ya da `technical-drawing`, ama önce modelin son
  revizyonunun `VERIFY_R<n>.md` dosyası var mı bak; yoksa önce `cad-verify`.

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
