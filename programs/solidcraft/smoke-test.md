# SolidCraft · duman testi

> Durum: draft. Adım 1, adım 3'ün komut satırı yolu ve MCP el sıkışması bu makinede SolidCraft 0.53.0 ile
> denendi (8 Aralık 2026). Ajan araçlarının yapılandırma parçaları kaynaktan ve bu hub'ın `tools/sync.py` biçiminden.

Amaç: Kurulumdan sonra ajanın SolidCraft ile basit bir parça kurup ölçebildiğini 5 dakikada göstermek.

## Amaç

Dört soru: SolidCraft kurulu mu, MCP sunucusu ajanına bağlı mı, ajan parça kurabiliyor mu, ölçtüğü sayı bizim
hesapladığımız sayıyla tutuyor mu.

## Test parçası

40 x 30 x 10 mm blok, ortasında Ø8 mm boydan boya delik. Taban Z=0'da, blok XY'de orijine ortalı.

Beklenen hacim, elle:

```
blok   = 40 * 30 * 10            = 12000.0 mm³
delik  = π * 4² * 10 = 160π      =   502.7 mm³
toplam = 12000 - 502.7           = 11497.3 mm³   (11497.345...)
```

Sınır kutusu 40 x 30 x 10 mm, yüz sayısı 7 (6 düzlem + 1 silindir), delik ekseni Z, x=0, y=0, yarıçap 4 mm.

## Adımlar

### 1. Kurulu mu (30 saniye)

```powershell
solidcraft-cli --version
```

Bu makinede denendi (8 Aralık 2026). Beklenen: `solidcraft-cli 0.53.0` ya da daha yeni bir sürüm.
Komut bulunamazsa: [install-windows.md](install-windows.md), "Sık karşılaşılan sorunlar".

### 2. MCP'yi ajanına bağla (2 dakika)

Bu hub'da en kısa yol, depo kökünde:

```powershell
python tools/sync.py
```

`programs/solidcraft/mcp.json` `"status": "active"` olduğu için bu komut üç dosyayı birden yazar. Elle yazmak
istersen parçalar şunlar (hepsi aynı sunucu: komut `solidcraft-cli`, argüman `mcp`):

**Claude Code**, tek komut (kaynak: `docs/mcp.md`, bu makinede denenmedi; kullanıcı ayarını değiştirir):

```powershell
claude mcp add solidcraft -- solidcraft-cli mcp
```

ya da proje kökünde `.mcp.json` (bu hub'da `tools/sync.py` üretir; biçim kaynak: `docs/mcp.md`):

```json
{
  "mcpServers": {
    "solidcraft": { "type": "stdio", "command": "solidcraft-cli", "args": ["mcp"] }
  }
}
```

**Codex**, `.codex/config.toml` (bu hub'da `tools/sync.py` üretir, bu makinede denenmedi):

```toml
[mcp_servers.solidcraft]
command = "solidcraft-cli"
args = ["mcp"]
```

**Antigravity**, `.agents/mcp_config.json` (bu hub'da `tools/sync.py` üretir, bu makinede denenmedi):

```json
{
  "mcpServers": {
    "solidcraft": { "command": "solidcraft-cli", "args": ["mcp"] }
  }
}
```

`solidcraft-cli` PATH'te değilse `command` yerine tam yolu yaz, JSON'da ters bölüleri ikile:
`"C:\\Program Files\\SolidCraft\\solidcraft-cli.exe"`. Ajanı yeniden başlat. Claude Code'da `/mcp` listesinde
`solidcraft` görünmeli.

Ajan olmadan sunucunun cevap verdiğini görmek için (hub kökünde):

```powershell
python skills/cad-solidcraft/scripts/mcp_smoke.py
```

Bu makinede denendi (8 Aralık 2026). Gerçek çıktı:

```
server: solidcraft 0.53.0, protocol 2025-06-18
tools: batch, body_topology, call_command, find_commands, inspect_design, measure, pending, skill_reference
volume: measured 11497.3 mm3, expected 11497.3 mm3, diff 0.0000 %
bbox size: [40.0, 30.0, 10.0] mm, faces: 7
hole: radius 4.000 mm, axis [0.0, 0.0, 1.0], at x=0.000 y=0.000
PASS
```

### 3. Ajana parça kurdur ve ölçtür (2 dakika)

Ajanına şu istemi ver:

```
SolidCraft ile 40 x 30 x 10 mm bir blok yap, tabanı Z=0'da, XY'de orijine ortalı. Üst yüzün ortasından
Ø8 mm boydan boya bir delik aç. L, W, T, D parametrelerini kullan. Önce beklenen hacmi elle hesapla, sonra
tek bir batch ile kur, measure ile hacmi, sınır kutusunu ve yüz sayısını ölç, body_topology ile deliğin
eksenini ve yarıçapını oku. Hesapladığın ve ölçtüğün değerleri bir tabloda yan yana yaz.
```

Beklenen sonuç: hacim 11497.3 mm³ (fark %0.01'in altında), kutu 40 x 30 x 10 mm, 7 yüz, delik yarıçapı 4 mm,
ekseni Z, x=0 y=0. Ajan sayıyı ölçmeden "tamam" derse test geçmemiştir.

Aynı parça MCP'siz, betikle (bu makinede denendi, 8 Aralık 2026):

```powershell
solidcraft-cli eval programs/solidcraft/examples/block-with-hole.json
```

Çıktıdan ilgili satırlar:

```
"area_mm2": 3950.7964473723096,
"faces": 7,
"volume_mm3": 11497.345175425633
```

## Beklenen ölçümler

| id | özellik | nominal | tolerans | ölçülen (bu makine) | birim | sonuç |
|---|---|---|---|---|---|---|
| V0 | katı sayısı | 1 | 0 | 1 | adet | GEÇTİ |
| V1 | hacim | 11497.3 | ±0.01% | 11497.3 | mm³ | GEÇTİ |
| D1 | sınır kutusu X, Y, Z | 40.00, 30.00, 10.00 | ±0.01 | 40.00, 30.00, 10.00 | mm | GEÇTİ |
| D2 | delik yarıçapı | 4.00 | ±0.01 | 4.00 | mm | GEÇTİ |
| D3 | delik ekseni x, y | 0.00, 0.00 | ±0.01 | 0.00, 0.00 | mm | GEÇTİ |
| F1 | yüz sayısı | 7 | 0 | 7 | adet | GEÇTİ |

### 4. Hata nasıl görünür, nasıl düzelir

| Ne görürsün | Ne demek | Ne yaparsın |
|---|---|---|
| `'solidcraft-cli' is not recognized` | PATH'te yok | yeni terminal, olmazsa tam yol (adım 2) |
| Ajanın araç listesinde `solidcraft` yok | yapılandırma okunmadı | `python tools/sync.py`, ajanı yeniden başlat; Claude Code'da `/mcp` |
| `` `position` [0, 0, 12] is not on a face of a body; pick a point on the face to drill `` | delik noktası yüzde değil (bu makinede denendi) | noktayı üst yüze koy: `[0, 0, "T"]` |
| `batch` cevabında `"ok": false`, `"rolled_back": true`, `failed.index` | bir adım hata verdi, hiçbir şey kalmadı (bu makinede denendi) | yalnız `failed.index` adımını düzelt, batch'i tekrar gönder |
| hacim 12000.0 mm³ | delik kesmedi ama "ok" dedi | delik konumunu ve yönünü düzelt, yeniden ölç |
| `` `height` is required `` | eksik parametre (bu makinede denendi, `call_command`) | `find_commands {"query":"solid.box","detail":true}` |

## Sonuç kaydı

| Tarih | Makine | SolidCraft | Ajan | Hacim | Sonuç |
|---|---|---|---|---|---|
| 2026-12-08 | Windows 11, Python 3.13 | 0.53.0 | `mcp_smoke.py` (ajansız MCP istemcisi) | 11497.3 mm³ | GEÇTİ |
| 2026-12-08 | Windows 11 | 0.53.0 | `solidcraft-cli eval` | 11497.3 mm³ | GEÇTİ |
| 2026-12-09 | Windows 11 Pro, Python 3.12, sıfır kurulum | 0.59.0 | `mcp_smoke.py` (ajansız MCP istemcisi) | 11497.3 mm³ | GEÇTİ |
| 2026-12-09 | Windows 11 Pro, sıfır kurulum | 0.59.0 | `solidcraft-cli eval` | 11497.345 mm³ | GEÇTİ |
| 2026-12-15 | Windows 11 Pro | 0.59.0 | Claude Code alt ajanı, adım 3 istemi (MCP `batch`, `measure`, `body_topology`); kayıtlı dosya ayrıca `solidcraft-cli eval` ile yeniden ölçüldü | 11497.345 mm³ | GEÇTİ |

Adım 3 Claude Code ile denendi (15 Aralık 2026): ajan beklenen hacmi önce elle hesapladı, tek `batch` ile kurdu,
7 yüz, 40 x 30 x 10 kutu, delik yarıçapı 4 mm ve Z ekseni ölçtü. Kaydetmede T18 tuzağı görüldü
([known-traps.md](known-traps.md)). Açık: Codex ve Antigravity ile adım 3 henüz denenmedi.
