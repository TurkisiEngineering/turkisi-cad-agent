---
name: fusion360
title: Fusion 360
description: Autodesk Fusion 360, driven through the fusion360-mcp-server (a Fusion add-in plus an MCP server started with uvx); Fusion must be running.
status: stub
route: mcp
units: to-verify
skill: cad-fusion360
cad_source: https://www.autodesk.com/products/fusion-360
mcp_source: https://github.com/faust-machines/fusion360-mcp-server
skill_source: none-upstream
cli: none
---

# Fusion 360 · program kartı

> Durum: taslak (stub). Bu dosya yayında birlikte doldurulacak.

Amaç: Fusion 360 için ajanın bilmesi gerekenleri tek yerde toplamak: bağlantı yolu, birimler, sınırlar, doğrulama.

## Bu program ne

Fusion 360, Autodesk'in CAD programıdır.

_Yayında doldurulacak._

## Ajan nasıl bağlanır

Ajan, fusion360-mcp-server üzerinden bağlanır: Fusion içinde `Fusion360MCP` eklentisi çalışır, MCP sunucusu `uvx` ile başlar (aday komut `mcp.json` içinde, kaynak: fusion360-mcp-server README). Fusion açık olmalı. Sunucu tanımı: [mcp.json](mcp.json) (durum: stub, yayında doğrulanacak).

_Yayında doldurulacak._

## Birincil kaynaklar

Her programın üç katmanı var: CAD programının kendisi, MCP sunucusu ve skill'ler. Bu program için nereden alınır:

| Katman | Nereden | Not |
|---|---|---|
| CAD programı | [Autodesk Fusion 360](https://www.autodesk.com/products/fusion-360) | masaüstü uygulaması |
| MCP | [faust-machines/fusion360-mcp-server](https://github.com/faust-machines/fusion360-mcp-server) | Fusion eklentisi + uvx ile MCP sunucusu |
| Skill | kaynak repoda skill yok | bu hub'da yazılacak: `skills/cad-fusion360/` |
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
