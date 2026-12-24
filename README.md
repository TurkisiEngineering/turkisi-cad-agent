[![Türkişi CAD Agent • KUMPAS ve delik konumu testi](docs/img/kumpas-agent.svg)](tests/cad-build123d/shifted-hole.md "Delik konumu testini aç")

# turkisi-cad-agent

Mekanik CAD için modelden bağımsız bir ajan merkezi. Türkişi Engineering tarafından hazırlanıyor.
Aynı klasörü Claude Code, OpenAI Codex ve Google Antigravity açabilir. Kullanıcı bir CAD programının adını
söylediğinde (SolidCraft, build123d, FreeCAD, Fusion 360) ajan yalnız o programın skill'ini ve MCP sunucusunu yükler.
Amaç: tek bir kaynaktan yönetilen, ölçmeden konuşmayan, her araçta aynı davranan bir CAD ajanı.

## v2 · Blender ile ürün görseli ve montaj animasyonu

[![İşlenmiş metal ve turuncu dişlilerle ürün çekimi](blender/examples/product.png)](blender/README.md)

[![Dişli çifti dönüyor, montaj açılıyor ve tekrar kapanıyor](blender/examples/assembly.gif)](blender/examples/assembly.mp4)

STEP, GLB veya STL'den düzenlenebilir Blender sahnesi, PNG ve MP4 üretin. Örnekte iki dişli
ters yönde dönüyor. Cıvatalar, bilezikler ve dişliler sırayla ayrılıp yerine oturuyor.
Kamera tüm hareketi kadrajda tutuyor. Stüdyo ışıkları ve yüzeyler yerel olarak oluşturuluyor.

```sh
python blender/run.py blender/examples/product.json --out out/product
python blender/run.py blender/examples/assembly.json --out out/assembly
```

[Kurulum ve örnekler](blender/README.md) · [MP4](blender/examples/assembly.mp4) ·
[10 araştırmanın bulguları](blender/RESEARCH.md) · [Ajanlar için konu dizini](blender/INDEX.md)

Blender yalnız ilgili istekte açılır. Standart CAD görünüşleri, çizimler, ölçümler ve STEP teslimi
mevcut yollarını kullanır. Ürün renderı ve animasyon bağımsız çıktı incelemesinden geçer.
Görseller ve hareketler tasarımın imalata uygunluğunu göstermez.

## Örnek proje: tek motorlu burç montaj makinesi

[![Döner tabla ilerliyor, robot parça taşıyor, pres burcu basıyor ve bıçak bitmiş parçayı oluğa doğru itiyor](examples/opus56-mechanical-automation/images/running.gif)](examples/opus56-mechanical-automation/README.md "Örnek projeyi aç")

Bu makineyi Claude Opus 5.6, depodaki ajan rolleriyle SolidCraft'ta sıfırdan tasarladı. Tek motor, dokuz kam ve bir Cenevre mekanizması
altı istasyonu birlikte çalıştırıyor: robot parçayı yüklüyor, pres burcu basıyor, bıçak bitmiş parçayı oluğa atıyor.

[![Patlatılmış görünüş: muhafaza, pres, döner tabla, robot, magazinler, kam mili ve tahrik](examples/opus56-mechanical-automation/images/exploded.jpg)](examples/opus56-mechanical-automation/images/exploded.jpg "Patlatılmış görünüşü büyüt")

**28 ölçünün 28'i doğruydu, makine yine de onay almadı.** Bağımsız inceleyici beş istasyon işlevini eksik buldu.
Örneğin burcun yüksekliğini kontrol eden prob, burç hiç olmasa da aynı değeri gösteriyordu.
Şartname 28 ölçüden 48 ölçüye çıktı, altıncı revizyon onaylandı.
Prototip yapılmadı, kuvvet ve tork sonuçları hesaptır.

[Örnek projeyi incele](examples/opus56-mechanical-automation/README.md) ·
[CAD dosyaları ve raporlar](https://github.com/TurkisiEngineering/turkisi-cad-hub/tree/main/yayinlar/2026-12-22-opus-56-cad/otomasyon) ·
[Canlı yayını izle](https://www.youtube.com/watch?v=BYmoY9qsriU)

## Örnek proje: döner dolum ve kapatma makinesi

[![Şişeler dolum karuselinden geçiyor, kapaklarını alıyor ve kapatma karuselinde sıkılıyor](examples/rotary-filling-capping/images/running.gif)](examples/rotary-filling-capping/README.md "Örnek projeyi aç")

Saatte 7200 şişe hedefiyle tasarlanmış, 24 dolum istasyonlu ve 8 kapatma başlıklı makine: 313 çeşit imalat parçası, 28 montaj.
Modeli Claude, SolidWorks'ün programlama arayüzünden betiklerle kurdu. SolidWorks bu deponun desteklediği programlar arasında değil.

**Çakışma taraması temizdi, bağımsız denetim yine de 8 kritik hata buldu.** Takılamayan cıvatalar, mili tutmayan kavramalar
ve hiçbir yere bağlı olmayan bir oluk vardı. Hepsi düzeltildi. Prototip yapılmadı, makine imalata hazır değil.

[Örnek projeyi incele](examples/rotary-filling-capping/README.md) ·
[SolidWorks dosyaları](https://github.com/TurkisiEngineering/makinalar/tree/main/dolum-kapatma-makinasi)

## v1 · Bağımsız inceleme ve teslim kontrolü

[![Yeni parça için şartname, modelleme, ölçüm ve bağımsız tasarım incelemesi](docs/img/kumpas-workflow.svg)](shared/workflow.md "Ajanların görevlerini incele")

Bir delik yanlış yerde olsa da parçanın hacmi ve dış ölçüleri doğru çıkabilir.
[Gerçek build123d denemesinde](tests/cad-build123d/shifted-hole.md) merkezden kaydırılan deliği
yalnız eksen konumu kontrolü yakaladı. Bu nedenle modelleyen, ölçen ve özgün isteğe göre inceleyen
ajanlar ayrı oturumlarda çalışır. Son kullanıcıya gidecek dosyalar da yeniden açılır.

| Örnek istek | İzlenen yol |
|---|---|
| “Yeni parça modelle” veya “şu deliği taşı” | Şartname, modelleme, tüm ölçüler, bağımsız tasarım incelemesi |
| “Taramadan parametrik modeli çıkar” | Kaynak analizi, tasarım akışı, bağımsız sapma kontrolü |
| “Bu modeli denetle, teknik resmini hazırla” | Şartname, ölçüm, tasarım incelemesi, çizim ve PDF kontrolü |
| “Bu STEP'in ölçülerini bildir” | Modeli değiştirmeden ölçüm ve raporun bağımsız kontrolü |

Ana ajan [iş akışını](shared/workflow.md) yönetir. `tools/workflow.py` devirleri kaydeder ve
teslimden önce dosya özetlerini, ölçümleri, kararları ve istenen çıktıları denetler. Araç ajanları
başlatmaz veya kimliklerinin gerçekliğini doğrulamaz. Bağımsız inceleme mümkün değilse çalışma taslak kalır.

[Araştırma ve tasarım kararları](docs/v1-arastirma.md) · [Ajanlar](agents/README.md) ·
[Testler](tests/README.md) · [v0 arşivi](https://github.com/TurkisiEngineering/turkisi-cad-agent/releases/tag/v0)

## Mimari

<img src="https://raw.githubusercontent.com/TurkisiEngineering/turkisi-cad-hub/main/kurs/sifirdan-cad/bolum-01/gorsel/01-buyuk-resim.png" alt="Büyük resim" width="100%">

<img src="https://raw.githubusercontent.com/TurkisiEngineering/turkisi-cad-hub/main/kurs/sifirdan-cad/bolum-01/gorsel/02-klasor-agaci.png" alt="Klasör ağacı" width="100%">

<img src="https://raw.githubusercontent.com/TurkisiEngineering/turkisi-cad-hub/main/kurs/sifirdan-cad/bolum-01/gorsel/03-tek-kaynak-uc-arac.png" alt="Tek kaynak, üç araç" width="100%">

Ders sayfası: [Sıfırdan Yapay Zekâ ile CAD · Bölüm 1](https://github.com/TurkisiEngineering/turkisi-cad-hub/tree/main/kurs/sifirdan-cad/bolum-01)

## Üç katman

- **programs/**: her CAD programı için bir adaptör. Program kartı, MCP tanımı, Windows kurulumu, duman testi,
  kurallar, bilinen tuzaklar ve doğrulama. Ayrıntı: [programs/README.md](programs/README.md)
- **skills/**: yöntemler. Agent Skills biçiminde `SKILL.md` dosyaları: her program için bir modelleme skill'i ve
  programdan bağımsız skill'ler (şartname, doğrulama, inceleme, DFM, STEP, görsel, teknik resim, tersine mühendislik).
  Ayrıntı: [skills/README.md](skills/README.md)
- **knowledge/**: mekanik tasarım bilgi kartları. Her kart tek konu, sayılar birim ve kaynakla.
  Ajan önce [knowledge/INDEX.md](knowledge/INDEX.md) dizinini okur, yalnız ilgili kartı açar.
  Ayrıntı: [knowledge/README.md](knowledge/README.md)

Bunların yanında **agents/** tasarım döngüsündeki rolleri tanımlar: şartname yazan, modelleyen, ölçen, inceleyen,
DFM kontrol eden, teknik resim ve görsel üreten. Ayrıntı: [agents/README.md](agents/README.md)

## Hangi araç neyi okur

| Araç | Talimat | Skill'ler | MCP | Ajanlar |
|---|---|---|---|---|
| Claude Code | `CLAUDE.md` → `AGENTS.md` | `.claude/skills/` | `.mcp.json` | `.claude/agents/` |
| OpenAI Codex | `AGENTS.md` | `.agents/skills/` | `.codex/config.toml` | `.codex/agents/` |
| Google Antigravity | `AGENTS.md` | `.agents/skills/` | `.agents/mcp_config.json` | `.agents/agents/` |

Elle yazılan tek kaynak `AGENTS.md`, `programs/`, `skills/`, `knowledge/`, `agents/`, `shared/` ve `templates/`
klasörleridir. Araçlara özel her şey `tools/sync.py` ile bu kaynaktan gerçek kopya olarak üretilir ve depoya
eklenir. Böylece düz bir `git clone` hemen çalışır.

## Birincil kaynaklar

Her CAD aracının üç katmanı var: program, MCP sunucusu, skill'ler. Önce birincil kaynağı kullanıyoruz, eksikleri seri ilerledikçe burada kapatıyoruz.

| Program | CAD | MCP | Skill |
|---|---|---|---|
| SolidCraft | [tangency-labs/solidcraft](https://github.com/tangency-labs/solidcraft) | aynı repo: `solidcraft-cli mcp`, belge `docs/mcp.md` | aynı repo: [`skills/`](https://github.com/tangency-labs/solidcraft/tree/main/skills) |
| build123d | [gumyr/build123d](https://github.com/gumyr/build123d) | [pzfreo/build123d-mcp](https://github.com/pzfreo/build123d-mcp) | aynı repo: [`src/build123d_mcp/skills/`](https://github.com/pzfreo/build123d-mcp/tree/main/src/build123d_mcp/skills) |
| Fusion 360 | [Autodesk Fusion 360](https://www.autodesk.com/products/fusion-360) | [faust-machines/fusion360-mcp-server](https://github.com/faust-machines/fusion360-mcp-server) | kaynak repoda skill yok |
| FreeCAD | [FreeCAD](https://www.freecad.org) | [neka-nat/freecad-mcp](https://github.com/neka-nat/freecad-mcp) | kaynak repoda skill yok |

Ayrıntı ve CLI seçenekleri: [programs/README.md](programs/README.md)

## Hızlı başlangıç

1. Depoyu klonla: `git clone https://github.com/TurkisiEngineering/turkisi-cad-agent.git`
2. Klasörü ajanında aç (Claude Code, Codex ya da Antigravity).
3. Python 3.11 veya üzeriyle `python tools/validate.py` ve `python tools/sync.py --check` çalıştır.
4. İşe uygun örnek planı incele veya ajana CAD programıyla birlikte isteğini yaz.

```sh
python tools/workflow.py plan --task reverse --outputs step drawing
python tools/workflow.py plan --task existing --outputs measure
python -m unittest discover -s tests
```

Planlama, kanıt kontrolü ve yazılım testleri Python standart kütüphanesini kullanır.
Gerçek geometri ölçümü için ilgili CAD programı ve çalışır bir adaptör gerekir.

## Klasör yapısı

```
turkisi-cad-agent/
  AGENTS.md            bütün araçlar için ortak talimat (tek kaynak)
  CLAUDE.md            Claude Code için AGENTS.md'yi içe aktarır
  programs/            solidcraft, build123d, freecad, fusion360
  skills/              using-cad-agent, cad-<program>, programdan bağımsız skill'ler
  knowledge/           alanlara göre bilgi kartları ve INDEX.md
  agents/              tasarım döngüsünün rolleri
  shared/              birimler, ölçüm ilkesi, çıktı biçimi, adlandırma, güvenlik
  templates/           yeni skill, program, kart ve ajan şablonları
  tools/               sync.py, validate.py, workflow.py, evidence.py
  docs/                araştırma ve tasarım kararları
  examples/            örnek projeler: ölçüm ve inceleme sonuçları, görseller
  tests/               skill testleri ve değerlendirmeleri
  .claude/ .agents/ .codex/ .mcp.json registry.json   ÜRETİLİR, elle düzenlenmez
```

## Durum tabloları

Bu tablolar `python tools/sync.py` ile yeniden üretilir.

### Programlar

<!-- BEGIN GENERATED:programs -->
<!-- GENERATED by tools/sync.py, do not edit. -->
| Program | Yol | Birim | MCP | Skill | Durum |
|---|---|---|---|---|---|
| [build123d](programs/build123d/PROGRAM.md) | mcp+python | mm | active | `cad-build123d` | draft |
| [FreeCAD](programs/freecad/PROGRAM.md) | mcp | mm | stub | `cad-freecad` | draft |
| [Fusion 360](programs/fusion360/PROGRAM.md) | mcp | cm | stub | `cad-fusion360` | draft |
| [SolidCraft](programs/solidcraft/PROGRAM.md) | mcp | mm | active | `cad-solidcraft` | draft |
<!-- END GENERATED:programs -->

### Skill'ler

<!-- BEGIN GENERATED:skills -->
<!-- GENERATED by tools/sync.py, do not edit. -->
| Skill | Durum |
|---|---|
| [cad-build123d](skills/cad-build123d/SKILL.md) | draft |
| [cad-freecad](skills/cad-freecad/SKILL.md) | draft |
| [cad-fusion360](skills/cad-fusion360/SKILL.md) | draft |
| [cad-solidcraft](skills/cad-solidcraft/SKILL.md) | draft |
| [cad-verify](skills/cad-verify/SKILL.md) | draft |
| [design-review](skills/design-review/SKILL.md) | draft |
| [design-spec](skills/design-spec/SKILL.md) | draft |
| [dfm-review](skills/dfm-review/SKILL.md) | draft |
| [render-views](skills/render-views/SKILL.md) | draft |
| [reverse-engineering](skills/reverse-engineering/SKILL.md) | draft |
| [step-exchange](skills/step-exchange/SKILL.md) | draft |
| [technical-drawing](skills/technical-drawing/SKILL.md) | draft |
| [using-cad-agent](skills/using-cad-agent/SKILL.md) | draft |
<!-- END GENERATED:skills -->

### Ajanlar

<!-- BEGIN GENERATED:agents -->
<!-- GENERATED by tools/sync.py, do not edit. -->
| Ajan | Durum |
|---|---|
| [cad-modeler](agents/cad-modeler.md) | draft |
| [design-reviewer](agents/design-reviewer.md) | draft |
| [dfm-reviewer](agents/dfm-reviewer.md) | draft |
| [drafter](agents/drafter.md) | draft |
| [output-reviewer](agents/output-reviewer.md) | draft |
| [renderer](agents/renderer.md) | draft |
| [reverse-analyst](agents/reverse-analyst.md) | draft |
| [spec-writer](agents/spec-writer.md) | draft |
| [verifier](agents/verifier.md) | draft |
<!-- END GENERATED:agents -->

### Bilgi alanları

<!-- BEGIN GENERATED:knowledge -->
<!-- GENERATED by tools/sync.py, do not edit. -->
| Alan | Kart | Stub |
|---|---|---|
| [assembly](knowledge/assembly/) | 2 | 0 |
| [dfm-additive](knowledge/dfm-additive/) | 4 | 0 |
| [dfm-machining](knowledge/dfm-machining/) | 3 | 0 |
| [dfm-moulding](knowledge/dfm-moulding/) | 5 | 0 |
| [dfm-other](knowledge/dfm-other/) | 3 | 0 |
| [enclosures](knowledge/enclosures/) | 5 | 0 |
| [fastening-joining](knowledge/fastening-joining/) | 7 | 0 |
| [machine-elements](knowledge/machine-elements/) | 7 | 0 |
| [materials](knowledge/materials/) | 3 | 0 |
| [mechanisms](knowledge/mechanisms/) | 7 | 0 |
| [tolerancing](knowledge/tolerancing/) | 5 | 0 |
| **Toplam** | **51** | **0** |
<!-- END GENERATED:knowledge -->

## Durum

14 Aralık 2026 itibarıyla:

- **Program kartları, skill'ler, roller, ortak kurallar:** ilk taslak (draft) yazıldı, birincil kaynaklardan.
- **SolidCraft ve build123d:** MCP sunucusu bir Windows makinede çalıştırıldı, duman testi parçası ölçüldü
  (40 x 30 x 10 mm blok, Ø8 delik, 11497.345 mm³). Bu ikisi `active`.
- **FreeCAD ve Fusion 360:** kaynak depolardan yazıldı, henüz hiçbir makinede denenmedi. MCP kayıtları `stub`;
  her sayfanın başında "bu makinede denenmedi" notu var. Duman testi geçince `active` yapılır.
- **SolidCraft ve build123d, ikinci makine:** 9 Aralık 2026'da sıfır kurulumla yeniden denendi, iki program da
  geçti. build123d için ajansız MCP testi eklendi: `skills/cad-build123d/scripts/mcp_smoke.py`.
- **Bilgi kartları (51):** hepsi taslak (draft). Her sayı açılıp okunmuş bir kaynağa bağlı, tek kaynaklı satırlar
  işaretli. Hiçbiri henüz gözden geçirilmiş (reviewed) değil; seride birlikte gözden geçiriliyor.
- **Testler:** GitHub Actions kaynakları, üretilen kopyaları, ölçüm karşılaştırıcısını ve iş akışlarını
  denetler. Gerçek CAD denemeleri ayrıca çalıştırılır.
- **Uçtan uca deneme:** Codex'te hazır STEP'in ölçümü ve bağımsız çıktı incelemesi ayrı oturumlarda
  çalıştırıldı. [Deneme kaydı](tests/README.md) kapsamı açıklar. Tüm rotalar ve tüm uygulamalarla
  uçtan uca doğrulama henüz yapılmadı.

İçerik "Sıfırdan Yapay Zekâ ile CAD" serisinde canlı yayında, öğrencilerle birlikte gelişiyor.
Hiçbir MCP sunucusu duman testi geçmeden etkinleştirilmez.

Katkı kuralları: [CONTRIBUTING.md](CONTRIBUTING.md)

## Lisans

Apache License 2.0. Ayrıntı: [LICENSE](LICENSE)
