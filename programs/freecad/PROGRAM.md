---
name: freecad
title: FreeCAD
description: FreeCAD open source parametric CAD, driven through the freecad-mcp server (an addon with an RPC server inside FreeCAD plus an MCP server started with uvx).
status: stub
route: mcp
units: mm
skill: cad-freecad
cad_source: https://www.freecad.org
mcp_source: https://github.com/neka-nat/freecad-mcp
skill_source: none-upstream
cli: none
---

# FreeCAD · program kartı

> Durum: taslak (stub). Bu dosya yayında birlikte doldurulacak.

Amaç: FreeCAD için ajanın bilmesi gerekenleri tek yerde toplamak: bağlantı yolu, birimler, sınırlar, doğrulama.

## Bu program ne

FreeCAD açık kaynak, parametrik bir 3B CAD programıdır.

_Yayında doldurulacak._

## Ajan nasıl bağlanır

Ajan, freecad-mcp üzerinden bağlanır: FreeCAD içinde `FreeCADMCP` eklentisinin RPC sunucusu çalışır, MCP sunucusu `uvx` ile başlar (aday komut `mcp.json` içinde, kaynak: freecad-mcp README). FreeCAD açık olmalı. Sunucu tanımı: [mcp.json](mcp.json) (durum: stub, yayında doğrulanacak).

_Yayında doldurulacak._

## Birincil kaynaklar

Her programın üç katmanı var: CAD programının kendisi, MCP sunucusu ve skill'ler. Bu program için nereden alınır:

| Katman | Nereden | Not |
|---|---|---|
| CAD programı | [FreeCAD](https://www.freecad.org) | masaüstü uygulaması |
| MCP | [neka-nat/freecad-mcp](https://github.com/neka-nat/freecad-mcp) | FreeCAD eklentisi + uvx ile MCP sunucusu |
| Skill | kaynak repoda skill yok | bu hub'da yazılacak: `skills/cad-freecad/` |
| CLI (isteğe bağlı) | yok |  |

Kaynak repodan skill alınırken lisansı ve kaynağı belirtilir. Eksikler seri ilerledikçe bu hub'da tamamlanır.

## Birimler ve eksenler

Ayrıntı: [conventions.md](conventions.md).

_Yayında doldurulacak._

## Yapabildikleri / yapamadıkları

_Yayında doldurulacak._

## Doğrulama

Ayrıntı: [verify.md](verify.md) ve [smoke-test.md](smoke-test.md).

_Yayında doldurulacak._
