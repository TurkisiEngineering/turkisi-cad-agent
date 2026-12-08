---
name: build123d
title: build123d
description: build123d Python CAD library, driven through the build123d-mcp server (persistent session, render, measure, export); plain Python scripts remain possible.
status: stub
route: mcp+python
units: mm
skill: cad-build123d
cad_source: https://github.com/gumyr/build123d
mcp_source: https://github.com/pzfreo/build123d-mcp
skill_source: https://github.com/pzfreo/build123d-mcp/tree/main/src/build123d_mcp/skills
cli: none
---

# build123d · program kartı

> Durum: taslak (stub). Bu dosya yayında birlikte doldurulacak.

Amaç: build123d için ajanın bilmesi gerekenleri tek yerde toplamak: bağlantı yolu, birimler, sınırlar, doğrulama.

## Bu program ne

build123d, Python ile parametrik CAD modeli yazmaya yarayan açık kaynak bir kütüphanedir.

_Yayında doldurulacak._

## Ajan nasıl bağlanır

Ajan, build123d-mcp sunucusu üzerinden bağlanır (aday komut `mcp.json` içinde, kaynak: build123d-mcp README). build123d bir Python kütüphanesi olduğu için düz Python betiğiyle de çalışılabilir. Sunucu tanımı: [mcp.json](mcp.json) (durum: stub, yayında doğrulanacak).

_Yayında doldurulacak._

## Birincil kaynaklar

Her programın üç katmanı var: CAD programının kendisi, MCP sunucusu ve skill'ler. Bu program için nereden alınır:

| Katman | Nereden | Not |
|---|---|---|
| CAD programı | [gumyr/build123d](https://github.com/gumyr/build123d) | Python kütüphanesi |
| MCP | [pzfreo/build123d-mcp](https://github.com/pzfreo/build123d-mcp) | uv ile çalışır, repo klonlamak gerekmez |
| Skill | aynı repo: [`src/build123d_mcp/skills/`](https://github.com/pzfreo/build123d-mcp/tree/main/src/build123d_mcp/skills) | b123d-modeling, b123d-edit, b123d-drawing, b123d-repair ve diğerleri |
| CLI (isteğe bağlı) | yok | Python betiği aynı işi görür |

Kaynak repodan skill alınırken lisansı ve kaynağı belirtilir. Eksikler seri ilerledikçe bu hub'da tamamlanır.

## Birimler ve eksenler

Ayrıntı: [conventions.md](conventions.md).

_Yayında doldurulacak._

## Yapabildikleri / yapamadıkları

_Yayında doldurulacak._

## Doğrulama

Ayrıntı: [verify.md](verify.md) ve [smoke-test.md](smoke-test.md).

_Yayında doldurulacak._
