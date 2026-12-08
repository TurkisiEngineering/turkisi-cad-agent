---
name: freecad
title: FreeCAD
description: FreeCAD open source parametric CAD, driven through the freecad-mcp server (an addon with an RPC server inside FreeCAD plus an MCP server started with uvx).
status: draft
route: mcp
units: mm
skill: cad-freecad
cad_source: https://www.freecad.org
mcp_source: https://github.com/neka-nat/freecad-mcp
skill_source: none-upstream
cli: none
---

# FreeCAD · program kartı

> Durum: taslak (draft). İçerik kaynak belgelerden yazıldı, **bu makinede denenmedi** (8 Aralık 2026).
> MCP tanımı `stub`: duman testi yayında geçince `active` olur.

Amaç: FreeCAD için ajanın bilmesi gerekenleri tek yerde toplamak: bağlantı yolu, birimler, sınırlar, doğrulama.

## Bu program ne

FreeCAD açık kaynak, parametrik bir 3B CAD programıdır (lisans LGPL-2.0-or-later, kaynak: indirme sayfası).
8 Aralık 2026'da indirme sayfasındaki sürüm **26.3** (3 Aralık 2026). Bu sürüm 1.1'in devamıdır: FreeCAD yılda üç
sürüme ve takvime dayalı numaraya geçti, sonraki sürüm 27.1 (kaynak:
[GitHub release 26.3](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3)). freecad-mcp belgeleri 1.1'e kadar
olan sürümleri anar.

## Ajan nasıl bağlanır

İki parça var (kaynak: freecad-mcp `README.md`, `docs/installation.md`):

1. **Eklenti** (`addon/FreeCADMCP`): FreeCAD içinde çalışır, XML-RPC sunucusu açar. Varsayılan adres
   `127.0.0.1:9875`. Başlatma: **MCP Addon** tezgâhı → **Start RPC Server**.
2. **MCP sunucusu** (`freecad-mcp` paketi): ajan aracı `uvx freecad-mcp` ile başlatır, stdio ile konuşur,
   RPC sunucusuna bağlanır. Python 3.12+ ister.

FreeCAD açık ve RPC sunucusu çalışıyor olmalı. Sunucu tanımı: [mcp.json](mcp.json). Kurulum:
[install-windows.md](install-windows.md). Güvenlik: `execute_code` FreeCAD içinde her Python kodunu kullanıcının
yetkisiyle çalıştırır; yalnız localhost kullan (kaynak: `docs/configuration.md`).

## Birincil kaynaklar

Her programın üç katmanı var: CAD programının kendisi, MCP sunucusu ve skill'ler. Bu program için nereden alınır:

| Katman | Nereden | Not |
|---|---|---|
| CAD programı | [FreeCAD](https://www.freecad.org) | masaüstü uygulaması, belgeler [wiki.freecad.org](https://wiki.freecad.org) |
| MCP | [neka-nat/freecad-mcp](https://github.com/neka-nat/freecad-mcp) | MIT lisansı; eklenti + uvx ile MCP sunucusu; okunan sürüm 0.1.33 (`package.xml`, commit 72ec8af, 29 Kasım 2026) |
| Skill | kaynak repoda skill yok | bu hub'da yazıldı: `skills/cad-freecad/` |
| CLI (isteğe bağlı) | yok | headless betik için `FreeCADCmd` var, `execute_code_headless` onu kullanır |

Kaynak repodan skill alınırken lisansı ve kaynağı belirtilir. Eksikler seri ilerledikçe bu hub'da tamamlanır.

## Birimler ve eksenler

mm; birimsiz sayı mm sayılır. Kutu ön sol köşesi orijinde, `Length` X, `Width` Y, `Height` Z. Silindir alt yüz
merkezi orijinde, eksen Z. MCP'de dönüşler derece. Ayrıntı ve kaynaklar: [conventions.md](conventions.md).

## Yapabildikleri / yapamadıkları

MCP araçları (kaynak: `docs/tools.md`): belge açma, listeleme, yeniden yükleme; nesne kurma, düzenleme, silme,
okuma; ekran görüntüsü; FreeCAD içinde Python (`execute_code`, arka planda `execute_code_async`, ayrı süreçte
`execute_code_headless`); durum (`get_rpc_status`, `get_task_status`); FreeCAD parça kütüphanesi; CalculiX ile
FEM (`run_fem_analysis`). Tam liste: `skills/cad-freecad/references/tool-reference.md`.

Sınırlar:

- `create_object` yalnız FreeCAD'in C++ tür sistemindeki türleri (`Part::`, `PartDesign::`, `Fem::` ...) ve
  `Part::Tube`, `Draft::Circle`, `Draft::Rectangle`, `Draft::Polygon`, `Draft::Wire` fabrikalarını kurar; gerisi
  `execute_code` ile (kaynak: `server.py`).
- Kısıtlı modda yalnız `Part::Box`, `Part::Cylinder`, `Part::Cone`, `Part::Sphere`, `Part::Torus`; Python, FEM,
  kütüphane ve dosya işlemleri kapalı (kaynak: `docs/restricted-mode.md`).
- Kısıtlı mod işletim sistemi kum havuzu değildir (kaynak: aynı belge).
- Eskiz (Sketcher) ve PartDesign özellikleri için tipli bir araç yok; `create_object` ile tür adı verilebilir
  ya da `execute_code` kullanılır. Açık: hangisinin daha güvenilir olduğu yayında denenecek.

## Doğrulama

Ölçüm `Shape` özelliklerinden gelir: `Volume`, `BoundBox`, `Solids`, `isValid()`. Betik başarısı geometriyi
onaylamaz (kaynak: `docs/execution.md`). Ayrıntı: [verify.md](verify.md) ve [smoke-test.md](smoke-test.md).
Tuzaklar: [known-traps.md](known-traps.md).
