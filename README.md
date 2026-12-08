# turkisi-cad-agent

Mekanik CAD için modelden bağımsız bir ajan merkezi. Türkişi Engineering tarafından hazırlanıyor.
Aynı klasörü Claude Code, OpenAI Codex ve Google Antigravity açabilir. Kullanıcı bir CAD programının adını
söylediğinde (SolidCraft, build123d, FreeCAD, Fusion 360) ajan yalnız o programın skill'ini ve MCP sunucusunu yükler.
Amaç: tek bir kaynaktan yönetilen, ölçmeden konuşmayan, her araçta aynı davranan bir CAD ajanı.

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
3. Üretilen dosyaları tazele: `python tools/sync.py`
4. Depoyu kontrol et: `python tools/validate.py`

Araçlar yalnız Python standart kütüphanesini kullanır, ek paket gerekmez.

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
  tools/               sync.py, validate.py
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
| [build123d](programs/build123d/PROGRAM.md) | mcp+python | mm | stub | `cad-build123d` | stub |
| [FreeCAD](programs/freecad/PROGRAM.md) | mcp | mm | stub | `cad-freecad` | stub |
| [Fusion 360](programs/fusion360/PROGRAM.md) | mcp | to-verify | stub | `cad-fusion360` | stub |
| [SolidCraft](programs/solidcraft/PROGRAM.md) | mcp | mm | stub | `cad-solidcraft` | stub |
<!-- END GENERATED:programs -->

### Skill'ler

<!-- BEGIN GENERATED:skills -->
<!-- GENERATED by tools/sync.py, do not edit. -->
| Skill | Durum |
|---|---|
| [cad-build123d](skills/cad-build123d/SKILL.md) | stub |
| [cad-freecad](skills/cad-freecad/SKILL.md) | stub |
| [cad-fusion360](skills/cad-fusion360/SKILL.md) | stub |
| [cad-solidcraft](skills/cad-solidcraft/SKILL.md) | stub |
| [cad-verify](skills/cad-verify/SKILL.md) | stub |
| [design-review](skills/design-review/SKILL.md) | stub |
| [design-spec](skills/design-spec/SKILL.md) | stub |
| [dfm-review](skills/dfm-review/SKILL.md) | stub |
| [render-views](skills/render-views/SKILL.md) | stub |
| [reverse-engineering](skills/reverse-engineering/SKILL.md) | stub |
| [step-exchange](skills/step-exchange/SKILL.md) | stub |
| [technical-drawing](skills/technical-drawing/SKILL.md) | stub |
| [using-cad-agent](skills/using-cad-agent/SKILL.md) | stub |
<!-- END GENERATED:skills -->

### Ajanlar

<!-- BEGIN GENERATED:agents -->
<!-- GENERATED by tools/sync.py, do not edit. -->
| Ajan | Durum |
|---|---|
| [cad-modeler](agents/cad-modeler.md) | stub |
| [design-reviewer](agents/design-reviewer.md) | stub |
| [dfm-reviewer](agents/dfm-reviewer.md) | stub |
| [drafter](agents/drafter.md) | stub |
| [renderer](agents/renderer.md) | stub |
| [spec-writer](agents/spec-writer.md) | stub |
| [verifier](agents/verifier.md) | stub |
<!-- END GENERATED:agents -->

### Bilgi alanları

<!-- BEGIN GENERATED:knowledge -->
<!-- GENERATED by tools/sync.py, do not edit. -->
| Alan | Kart | Stub |
|---|---|---|
| [assembly](knowledge/assembly/) | 2 | 2 |
| [dfm-additive](knowledge/dfm-additive/) | 4 | 4 |
| [dfm-machining](knowledge/dfm-machining/) | 3 | 3 |
| [dfm-moulding](knowledge/dfm-moulding/) | 5 | 5 |
| [dfm-other](knowledge/dfm-other/) | 3 | 3 |
| [enclosures](knowledge/enclosures/) | 5 | 5 |
| [fastening-joining](knowledge/fastening-joining/) | 7 | 7 |
| [machine-elements](knowledge/machine-elements/) | 7 | 7 |
| [materials](knowledge/materials/) | 3 | 3 |
| [mechanisms](knowledge/mechanisms/) | 7 | 7 |
| [tolerancing](knowledge/tolerancing/) | 5 | 5 |
| **Toplam** | **51** | **51** |
<!-- END GENERATED:knowledge -->

## Durum

8 Aralık 2026 itibarıyla bu depoda yalnız iskelet var: klasörler, kurallar, şablonlar ve araçlar.
Program kartları, skill'ler ve bilgi kartları henüz taslak (stub). İçerik "Sıfırdan Yapay Zekâ ile CAD" serisinde
canlı yayında, öğrencilerle birlikte yazılıyor. Hiçbir MCP sunucusu yayında test edilmeden etkinleştirilmez.

Katkı kuralları: [CONTRIBUTING.md](CONTRIBUTING.md)

## Lisans

Apache License 2.0. Ayrıntı: [LICENSE](LICENSE)
