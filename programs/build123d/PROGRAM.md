---
name: build123d
title: build123d
description: build123d Python CAD library, driven through the build123d-mcp server (persistent session, render, measure, validate, export); plain Python scripts remain possible.
status: draft
route: mcp+python
units: mm
skill: cad-build123d
cad_source: https://github.com/gumyr/build123d
mcp_source: https://github.com/pzfreo/build123d-mcp
skill_source: https://github.com/pzfreo/build123d-mcp/tree/main/src/build123d_mcp/skills
cli: none
---

# build123d · program kartı

Durum: taslak (draft). 8 Aralık 2026'da bu makinede denenenler işaretli; geri kalanı kaynakta yazanlardır.

## Bu program ne

build123d, Python ile parametrik B-rep CAD modeli yazmaya yarayan açık kaynak bir kütüphanedir (OpenCascade
çekirdeği, Apache 2.0). Ayrı bir pencere ya da uygulama yoktur: model Python kodudur, çıktı STEP, STL, SVG, DXF
dosyasıdır. Kodun kendisi tasarımın kaydıdır, bu yüzden git ile sürümlenir.

## Ajan nasıl bağlanır

İki yol var:

| Yol | Ne | Ne zaman |
|---|---|---|
| MCP | `build123d-mcp` sunucusu: kalıcı Python oturumu, `execute`, `measure`, `validate`, `render_view`, `export` ve 40'tan fazla araç | ajan adım adım kurup her adımı ölçecekse, görüntü (render) istiyorsan; varsayılan yol |
| Python | ajan bir `.py` betiği yazar, `python` ile çalıştırır, STEP'i `skills/cad-build123d/scripts/measure.py` ile ölçer | MCP bağlı değilse, CI'da, tekrar üretilebilir son betik için |

Sunucu tanımı: [mcp.json](mcp.json). Durum `active`: 8 Aralık 2026'da Windows 11'de komut başladı, `initialize`
ve `tools/list` yanıt verdi (build123d-mcp 0.3.91, 48 araç), `health_check` dört yeteneği de `ok` döndü.

## Birincil kaynaklar

| Katman | Nereden | Not |
|---|---|---|
| CAD programı | [gumyr/build123d](https://github.com/gumyr/build123d) | Python kütüphanesi, Apache 2.0, Python 3.11 ile 3.14 arası (`pyproject.toml`) |
| MCP | [pzfreo/build123d-mcp](https://github.com/pzfreo/build123d-mcp) | uv ile çalışır, repo klonlamak gerekmez, Apache 2.0 |
| Skill | aynı repo: [`src/build123d_mcp/skills/`](https://github.com/pzfreo/build123d-mcp/tree/main/src/build123d_mcp/skills) | b123d-modeling, b123d-edit, b123d-repair, b123d-drawing (sunucu kodunda drawing "DEPRECATED" yazıyor) |
| CLI (isteğe bağlı) | yok | Python betiği aynı işi görür |

Hub skill'i: `skills/cad-build123d/SKILL.md` (ince bir yönlendirici; ayrıntı upstream skill'lerde).

## Birimler ve eksenler

mm, Z yukarı, ilkeller (Box, Cylinder) varsayılan olarak merkezde durur. Ayrıntı: [conventions.md](conventions.md).

## Yapabildikleri / yapamadıkları

Yapabildikleri (kaynak: build123d-mcp README ve `llms.md`; işaretliler bu makinede denendi):

- Kalıcı oturumda build123d kodu çalıştırmak (`execute`, denendi)
- Hacim, alan, sınır kutusu, topoloji, yüzey envanteri ölçmek (`measure`, denendi)
- Geçerlilik kapısı: tek katı, su geçirmez, manifold, BRepCheck (`validate`, denendi)
- PNG, SVG render; STEP, STL dışa aktarma (`health_check` ile denendi)
- Delik, boss, havşa bulmak; 3B baskıya uygunluk; anlık görüntü (snapshot) alıp geri dönmek; STEP/STL içe aktarmak

Yapamadıkları ya da sınırları:

- `execute` içinde dosya, ağ, kabuk erişimi yok: `os`, `pathlib`, `subprocess`, `open` engelli (kaynak: `llms.md`, "Sandbox").
  Dosyaya yazma `export` aracıyla yapılır.
- Her `execute` için süre sınırı var, varsayılan 120 s (kaynak: `llms.md`).
- Görsel arayüz yok; görüntü `render_view` ile dosya olarak gelir.
- build123d-mcp 0.3.91 build123d'yi `>=0.10,<0.14` aralığına sabitliyor (kaynak: `pyproject.toml`); 8 Aralık 2026'da
  build123d'nin son sürümü v0.14.0. Yani MCP içindeki build123d ile kendi `pip install build123d` sürümün farklı olabilir.

## Doğrulama

Ayrıntı: [verify.md](verify.md), ilk test: [smoke-test.md](smoke-test.md), kurulum: [install-windows.md](install-windows.md),
tuzaklar: [known-traps.md](known-traps.md), örnekler: [examples/README.md](examples/README.md).
