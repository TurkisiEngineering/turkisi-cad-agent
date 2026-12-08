---
name: fusion360
title: Fusion 360
description: Autodesk Fusion 360, driven through the fusion360-mcp-server (a Fusion add-in on localhost 9876 plus an MCP server started with uvx); Fusion must be running; all tool lengths are in centimetres.
status: draft
route: mcp
units: cm
skill: cad-fusion360
cad_source: https://www.autodesk.com/products/fusion-360
mcp_source: https://github.com/faust-machines/fusion360-mcp-server
skill_source: none-upstream
cli: none
---

# Fusion 360 · program kartı

> Durum: taslak (draft). İçerik birincil kaynaktan yazıldı, bu makinede denenmedi.
> Kaynak: [faust-machines/fusion360-mcp-server](https://github.com/faust-machines/fusion360-mcp-server),
> `main` dalı, commit `19b9f1e`, 8 Aralık 2026'da okundu. İlk başarılı duman testinden sonra
> [smoke-test.md](smoke-test.md) içindeki "Doğrulama kaydı" doldurulur.

## Bu program ne

Fusion 360, Autodesk'in masaüstü CAD programıdır. Bu hub'da ajan Fusion'ı fusion360-mcp-server üzerinden sürer.
Kaynak repo kendini "Beta" olarak tanımlar: araçların davranışı sürümler arasında değişebilir (kaynak: README).

## Ajan nasıl bağlanır

İki parça var (kaynak: README "How it works"):

```
MCP istemcisi ←(stdio MCP)→ fusion360-mcp-server ←(TCP :9876)→ Fusion360MCP eklentisi ←(CustomEvent)→ Fusion ana iş parçacığı
```

1. **Fusion360MCP eklentisi**: Fusion'ın AddIns klasörüne kopyalanır, Fusion içinde çalıştırılır,
   `localhost:9876` üzerinde dinler.
2. **MCP sunucusu**: PyPI'daki `fusion360-mcp-server` paketi, `uvx fusion360-mcp-server --mode socket` ile başlar.

Fusion açık ve eklenti çalışıyor olmalı; yoksa her araç "Not connected" hatası verir (kaynak: `AGENTS.md`
"Troubleshooting"). Sunucu tanımı: [mcp.json](mcp.json) (durum: stub, yayında doğrulanınca `active` olur).
Kurulum: [install-windows.md](install-windows.md).

## Birincil kaynaklar

Her programın üç katmanı var: CAD programının kendisi, MCP sunucusu ve skill'ler. Bu program için nereden alınır:

| Katman | Nereden | Not |
|---|---|---|
| CAD programı | [Autodesk Fusion 360](https://www.autodesk.com/products/fusion-360) | masaüstü uygulaması |
| MCP | [faust-machines/fusion360-mcp-server](https://github.com/faust-machines/fusion360-mcp-server) | Fusion eklentisi + uvx ile MCP sunucusu, lisans MIT |
| Skill | kaynak repoda skill yok | bu hub'da yazıldı: `skills/cad-fusion360/` |
| CLI (isteğe bağlı) | yok |  |

Kaynak repodan alınan araç listesi ve notlar MIT lisanslıdır (Copyright (c) 2025 Faust Network, Inc.).

### Alternatif

Autodesk'in kendi yerel MCP sunucusu da var: "Autodesk Fusion MCP Server". Çalışan Fusion masaüstü oturumunu
MCP istemcisine bağlar, Fusion içinde Preferences > General > API altından açılır, aynı makinede yerel çalışır
(kaynak: [Fusion MCP genel bakış](https://help.autodesk.com/cloudhelp/ENU/Fusion-MCP/files/FMCP-OVERVIEW.htm)).
Bu hub'ın yolu o değil; bu kart ve skill yalnız fusion360-mcp-server için yazıldı.

## Birimler ve eksenler

- Araçlara verilen ve araçlardan dönen bütün uzunluklar **santimetre**. README: "All Fusion API units are
  centimeters". Autodesk API belgesi: uzunluklar her zaman cm, açılar her zaman radyan
  ([Basic Concepts](https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/BasicConcepts_UM.htm)).
- Bu yüzden `units: cm`. Şartname mm ise ajan her sayıyı 10'a böler: 40 mm → `4.0`.
- İstisnalar: `create_parameter` birimi ayrıca alır (`mm`, `cm`, `in`, `deg`), `create_box_parametric`
  `'56 mm'` gibi ifade kabul eder, `import_mesh` birim bilir (kaynak: `src/fusion360_mcp/tools.py`, README).

Ayrıntı: [conventions.md](conventions.md).

## Yapabildikleri / yapamadıkları

- 93 araç: sahne sorgusu, eskiz, özellikler (extrude, revolve, hole, fillet, shell ...), gövde işlemleri,
  doğrudan primitifler, yüzey, sac metal, montaj, ölçüm, parametre, dışa aktarma, CAM, `execute_code`,
  `render_view` (kaynak: README "Available Tools (93)"). Gruplu liste: `skills/cad-fusion360/references/tools.md`.
- **(2026+)** işaretli araçlar yeni bir Fusion sürümü ister (README).
- Her çağrıda tek işlem. Birden çok işlemi tek çağrıda yapmak eklentiyi çökertir (README "Notes").
- Bir komut 30 saniyeyi aşarsa iptal edilir, `TIMEOUT` döner; değiştiren komutlar otomatik tekrar edilmez
  (README "Notes").
- Socket'te kimlik doğrulama yok: yalnız localhost (README "Security note").
- Windows'ta upstream'in test ettiği Fusion sürümü belirtilmemiş; README testi Fusion 2705.1.15 (macOS arm64)
  üzerinde yapıldığını yazar. Açık: Windows davranışı yayında bakılacak.

Tuzaklar: [known-traps.md](known-traps.md).

## Doğrulama

Ölçüm `get_bounding_box`, `get_physical_properties`, `get_object_info`, `measure_distance` ile yapılır; her
değiştiren çağrıdan sonra sahne tekrar okunur. Ayrıntı: [verify.md](verify.md) ve [smoke-test.md](smoke-test.md).
