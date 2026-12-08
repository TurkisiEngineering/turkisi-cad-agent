---
name: solidcraft
title: SolidCraft
description: SolidCraft open source parametric 3D CAD application, driven through its own MCP server (solidcraft-cli mcp); skills and an optional CLI come from the same repository.
status: draft
route: mcp
units: mm
skill: cad-solidcraft
cad_source: https://github.com/tangency-labs/solidcraft
mcp_source: https://github.com/tangency-labs/solidcraft
skill_source: https://github.com/tangency-labs/solidcraft/tree/main/skills
cli: solidcraft-cli (optional)
---

# SolidCraft · program kartı

> Durum: draft. 8 Aralık 2026'da bu makinede SolidCraft 0.53.0 ile denendi (Windows 11). Kaynakta en yeni sürüm
> 0.58.2 (8 Aralık 2026); yeni sürümde farklı çıkan bir şey olursa [known-traps.md](known-traps.md) dosyasına yaz.

Amaç: SolidCraft için ajanın bilmesi gerekenleri tek yerde toplamak: bağlantı yolu, birimler, sınırlar, doğrulama.

## Bu program ne

SolidCraft, Rust ile yazılmış, açık kaynaklı, parametrik bir 3B CAD uygulamasıdır: masaüstü, tarayıcı, başsız
komut satırı (`solidcraft-cli`) ve MCP sunucusu aynı komutları çalıştırır (kaynak: SolidCraft README). Eskizler ve
kısıtlar, ekstrüzyon, döndürme, süpürme, loft, kavis, pah, kabuk, delik, diş, desen, ayna, parametreler, montaj,
sac metal ve STEP, STL, 3MF giriş çıkışı vardır. Kaynak, uygulamayı "basit parçalar için erken ama kullanılabilir"
diye tanıtır.

## Ajan nasıl bağlanır

Ajan, SolidCraft'ın kendi MCP sunucusuna stdio üzerinden bağlanır: `solidcraft-cli mcp`. Sunucu tanımı:
[mcp.json](mcp.json) (durum: `active`, bu makinede el sıkışma ve araç listesi denendi).

- Uygulama kapalıysa sunucu kendi içinde başsız (headless) bir tasarım oturumu açar. Pencere açılmaz.
- Uygulama açıksa ve **Preferences › Assistant › Agents through MCP › Let AI agents connect** açıksa sunucu
  uygulamaya bağlanır, öğrenci modelin oluştuğunu pencerede izler (kaynak: `docs/mcp.md`, bu makinede denenmedi).
- `--headless` bayrağı her zaman başsız oturumu zorlar.
- MCP olmadan aynı komutlar bir JSON betiğiyle çalışır: `solidcraft-cli eval betik.json` (ölçer, dosya yazmaz),
  `solidcraft-cli run betik.json --out parca.step --save parca.sc`.

Sunucu listede 8 çekirdek araç verir: `find_commands`, `call_command`, `batch`, `inspect_design`, `measure`,
`body_topology`, `skill_reference`, `pending`. Diğer bütün işler bir komuttur (`solid.box`, `solid.hole`, ...):
`find_commands` ile bulunur, `call_command` ile ya da bir `batch` adımı olarak çalıştırılır.

## Birincil kaynaklar

| Katman | Nereden | Not |
|---|---|---|
| CAD programı | [tangency-labs/solidcraft](https://github.com/tangency-labs/solidcraft), belgeler [docs.solidcraft.io](https://docs.solidcraft.io/) | masaüstü uygulaması, Windows MSI |
| MCP | aynı repo: `solidcraft-cli mcp`, belge `docs/mcp.md` | programla birlikte gelir |
| Skill | aynı repo: [`skills/`](https://github.com/tangency-labs/solidcraft/tree/main/skills) | solidcraft-modeling, -editing, -checking, -mechanisms, -sheetmetal, -reporting, -plugins |
| CLI (isteğe bağlı) | aynı repo: `solidcraft-cli` | JSON komut betiği çalıştırır, ölçer, STEP yazar |

Skill'ler SolidCraft'ın içine gömülüdür: MCP aracı `skill_reference {"skill":"solidcraft-modeling"}` onları
dosya erişimi olmadan verir. Lisans: kod MIT ya da Apache-2.0 (seçimli); SolidCraft adı, logosu ve simgeleri ayrı
bir marka lisansıyla (`LICENSE-BRAND`) korunur. Bu hub upstream skill'leri kopyalamaz, onlara yönlendirir:
`skills/cad-solidcraft/SKILL.md`.

## Birimler ve eksenler

Uzunluk mm, açı ifadelerde derece (`"30 deg"`), Z yukarı. Ayrıntı: [conventions.md](conventions.md).

## Yapabildikleri / yapamadıkları

Bu makinede denenenler (0.53.0):

- Kutu ve delik gibi ilkel özelliklerle parametrik parça, tek `batch` çağrısında; başarısız adımda `batch` her şeyi geri alır.
- `measure` ile hacim, alan, sınır kutusu, ağırlık merkezi, yüz sayısı; `body_topology` ile delik ekseni ve yarıçapı.
- `solidcraft-cli run` ile STEP ve `.sc` yazmak, kayıtlı tasarımda `--param` ile ölçü değiştirip yeniden ölçmek.
- `solidcraft-cli snapshot` ile başsız PNG görüntü.

Kaynakta yazan ama burada denenmeyenler: montaj ve hareket, sac metal ve açınım, teknik resim, render, eklentiler,
canlı uygulamaya köprü (`--connect`). Kaynağa göre 76 referans parçanın 75'i hacim, alan, ağırlık merkezi ve sınır
kutusunda tutuyor (kaynak: README, `docs/oracle.md`).

Bilinen sınırlar: [known-traps.md](known-traps.md).

## Doğrulama

Her aşamadan sonra `measure`, delik ve pim konumları için `body_topology`. Ayrıntı: [verify.md](verify.md).
İlk kurulum testi: [smoke-test.md](smoke-test.md). Doğrulanmış örnekler: [examples/README.md](examples/README.md).
