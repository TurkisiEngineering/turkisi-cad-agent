---
name: solidcraft
title: SolidCraft
description: SolidCraft open source parametric 3D CAD application, driven through its own MCP server (solidcraft-cli mcp); skills and an optional CLI come from the same repository.
status: stub
route: mcp
units: mm
skill: cad-solidcraft
cad_source: https://github.com/tangency-labs/solidcraft
mcp_source: https://github.com/tangency-labs/solidcraft
skill_source: https://github.com/tangency-labs/solidcraft/tree/main/skills
cli: solidcraft-cli (optional)
---

# SolidCraft · program kartı

> Durum: taslak (stub). Bu dosya yayında birlikte doldurulacak.

Amaç: SolidCraft için ajanın bilmesi gerekenleri tek yerde toplamak: bağlantı yolu, birimler, sınırlar, doğrulama.

## Bu program ne

SolidCraft bağımsız, parametrik bir 3B CAD uygulamasıdır.

_Yayında doldurulacak._

## Ajan nasıl bağlanır

Ajan, SolidCraft'ın kendi MCP sunucusu üzerinden bağlanır: `solidcraft-cli mcp` (aday komut, kaynak: SolidCraft README). İsteğe bağlı olarak aynı komutlar `solidcraft-cli run` ile MCP'siz de çalışır. Sunucu tanımı: [mcp.json](mcp.json) (durum: stub, yayında doğrulanacak).

_Yayında doldurulacak._

## Birincil kaynaklar

Her programın üç katmanı var: CAD programının kendisi, MCP sunucusu ve skill'ler. Bu program için nereden alınır:

| Katman | Nereden | Not |
|---|---|---|
| CAD programı | [tangency-labs/solidcraft](https://github.com/tangency-labs/solidcraft) | masaüstü uygulaması |
| MCP | aynı repo: `solidcraft-cli mcp`, belge `docs/mcp.md` | programla birlikte gelir |
| Skill | aynı repo: [`skills/`](https://github.com/tangency-labs/solidcraft/tree/main/skills) | solidcraft-modeling, -editing, -checking, -mechanisms, -sheetmetal, -reporting, -plugins |
| CLI (isteğe bağlı) | aynı repo: `solidcraft-cli` | JSON komut betiği çalıştırır |

Kaynak repodan skill alınırken lisansı ve kaynağı belirtilir. Eksikler seri ilerledikçe bu hub'da tamamlanır.

## Birimler ve eksenler

Ayrıntı: [conventions.md](conventions.md).

_Yayında doldurulacak._

## Yapabildikleri / yapamadıkları

_Yayında doldurulacak._

## Doğrulama

Ayrıntı: [verify.md](verify.md) ve [smoke-test.md](smoke-test.md).

_Yayında doldurulacak._
