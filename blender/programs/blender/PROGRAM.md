---
name: blender
title: Blender
description: Render prepared CAD assemblies and animation shots locally with Blender and Cycles.
status: draft
route: mcp+python
units: mm
skill: studio
cad_source: https://www.blender.org/
mcp_source: https://github.com/TurkisiEngineering/turkisi-cad-agent/blob/main/blender/server.py
skill_source: https://github.com/TurkisiEngineering/turkisi-cad-agent/tree/main/blender/skills/studio
cli: blender
---

# Blender program kartı

Blender, CAD montajının bir kopyasından görsel ve animasyon üretir. Mekanik ölçüler
ve tasarım onayı kaynak CAD programında kalır. Bu kartı yalnız Blender işi için aç.

## Birincil kaynaklar

| Katman | Kaynak |
|---|---|
| Sahne ve render | [Blender](https://www.blender.org/download/), [komut satırı](https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html) |
| Yerel MCP | [Bu deponun sunucusu](../../server.py), [kayıt](mcp.json), [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) |
| Beceri | [Stüdyo](../../skills/studio/SKILL.md) |

## Çalıştırma ve birimler

- Varsayılan yol [run.py](../../run.py) ile arka planda yeni bir sahne açar.
  Eklenti gerektirmez. Blender çalıştırılabilir dosyasını `BLENDER_BIN` ile seçebilirsin.
- Yalnız araç sunucusu istendiğinde [MCP kılavuzunu](../../docs/mcp.md) aç.
  `mcp.json` içindeki `status` alanı `active` olmalı. Sunucu yalnız stdio ile çalışır.
- Çekim ayarlarında öteleme, dönme merkezi ve pah milimetre cinsindendir.
  Blender dünya uzayı metre ve Z yukarı kullanır. Dönüş açıları derecedir.
  STL için birim açıkça yazılır. [Aktarım ayrıntılarını](../../docs/cad.md) incele.

## Doğrulama

Önce montaj ağacını ve eksenleri denetle. Sonra sahneyi, ürünü gösteren kareyi
ve istenmişse videoyu yeniden aç. Kaynak dosya ve teslim özetlerini
`render/manifest.json` ile karşılaştır. [Teslim denetimini](../../docs/review.md) uygula.
