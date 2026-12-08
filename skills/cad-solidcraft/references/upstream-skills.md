# cad-solidcraft · upstream skill eşlemesi

> Durum: draft. Kaynak: <https://github.com/tangency-labs/solidcraft/tree/main/skills> (8 Aralık 2026) ve
> `docs/mcp.md`. `skill_reference` davranışı bu makinede SolidCraft 0.53.0 ile denendi.

SolidCraft'ın kendi skill'leri komut biçimlerini, kimlikleri, düzlem eksenlerini ve tuzakları anlatır. Bu hub
onları kopyalamaz; hangi işte hangisinin okunacağını söyler.

## Liste

| Skill | Ne zaman (upstream açıklamasından özet) | Gömülü dosyalar (`skill_reference`) |
|---|---|---|
| `solidcraft-modeling` | yeni parça: kutu, braket, plaka, flanş, her türlü katı | `SKILL.md`, `reference.md` |
| `solidcraft-editing` | var olan tasarımı büyütmek, kesimi taşımak, deliği değiştirmek, sabit değeri parametrik yapmak, hata veren özellik | `SKILL.md` (reference olarak modeling'inkini kullanır) |
| `solidcraft-checking` | modeling ve editing'in yanında: parametre aralıkları, her izinli değer, STEP karşılaştırma, regresyon testi, git, build123d / CadQuery / OpenSCAD'den taşıma | `SKILL.md`, `reference/porting.md` |
| `solidcraft-mechanisms` | montaj, eklem, hareket bağı, kapalı döngü, temas, hareket etüdü | `SKILL.md`, `reference.md` |
| `solidcraft-sheetmetal` | flanş, segment, kıvrım, açınım, DXF, büküm tablosu | `SKILL.md`, `reference.md` |
| `solidcraft-reporting` | çökme, yanlış sayı, donma: küçük tekrar betiği ve hata raporu | `SKILL.md`, `reference/report-template.md` |
| `solidcraft-plugins` | eklenti ve içe aktarıcı yazmak | gömülü değil, yalnız repoda |

Upstream README'ye göre modelleme skill'leri SolidCraft 0.8 ve sonrası için yazılmıştır; `solidcraft-checking`
içindeki bazı gerçekler 0.46.2 ve 0.21.0'a göre kaydedilmiştir.

## Yükleme

1. **MCP aracı** (her ajanda çalışır, dosya erişimi gerekmez):

   ```
   skill_reference {"skill":"solidcraft-modeling"}                    -> reference.md
   skill_reference {"skill":"solidcraft-modeling","file":"SKILL.md"}  -> iş akışı
   ```

   Bu makinede: `SKILL.md` 9676 karakter döndü; bilinmeyen ad şunu döndürdü:
   `Unknown skill. Available skills: solidcraft-checking, solidcraft-editing, solidcraft-mechanisms,
   solidcraft-modeling, solidcraft-reporting, solidcraft-sheetmetal`.
2. **Komut satırı**: `solidcraft-cli skill solidcraft-modeling reference.md` (kaynak: `docs/mcp.md`).
   0.53.0'da bu alt komut yok, kullanım metni basıp çıkıyor (denendi).
3. **Kalıcı kurulum** (kaynak: upstream `skills/README.md`, bu makinede denenmedi): klasörleri
   `~/.claude/skills/` altına kopyalamak. Bu hub'da önerilmez: hub kuralı yalnız seçilen programın skill'ini
   yükler, gömülü kopya da SolidCraft sürümüyle zaten uyumludur.

## Sıra

Yeni parça: `cad-solidcraft` (bu skill) → `solidcraft-modeling` SKILL.md → gerekirse reference.md.
Değişiklik: `solidcraft-editing` → modeling reference. Teslimden önce: `solidcraft-checking` adım 3 (her izinli
değer) ve hub'ın `cad-verify` skill'i.
