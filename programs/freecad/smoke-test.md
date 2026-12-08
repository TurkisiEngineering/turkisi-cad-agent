# FreeCAD · duman testi

> Durum: taslak (draft). Kaynak: [neka-nat/freecad-mcp](https://github.com/neka-nat/freecad-mcp) belgeleri
> (`README.md`, `docs/installation.md`, `docs/tools.md`, `docs/configuration.md`) ve FreeCAD resmî belgeleri.
> **Bu makinede denenmedi**: FreeCAD kurulu değildi. Beklenen sayılar elle hesaplandı, ölçülmedi.
>
> Doğrulama kaydı: [ ] ilk öğrenci ya da canlı yayın bu testi geçti. Tarih, FreeCAD, freecad-mcp, ajan aracı: `____`

Amaç: 5 ile 10 dakikada ajanın FreeCAD'e bağlandığını, basit bir parça kurduğunu ve onu **ölçtüğünü** görmek.

## Test parçası

40 x 30 x 10 mm blok, ortasında Ø8 mm boydan boya delik.

| Büyüklük | Hesap | Beklenen |
|---|---|---|
| Blok hacmi | 40 · 30 · 10 | 12000 mm³ |
| Delik hacmi | π · 4² · 10 = 160π | 502.655 mm³ |
| **Parça hacmi** | 12000 - 160π | **11497.345 mm³** |
| Sınır kutusu | X · Y · Z | 40.000 x 30.000 x 10.000 mm |
| Katı sayısı | | 1 |
| Geçerlilik | `Shape.isValid()` | `True` |

Tolerans: hacim için ±0.01 mm³, boylar için ±0.001 mm yeter (bizim seçimimiz, kaynakta sayı yok).

## Adımlar

### 1. FreeCAD'i kur (2 dk)

Resmî indirme sayfası: [https://www.freecad.org/downloads.php](https://www.freecad.org/downloads.php).
Ayrıntı: [install-windows.md](install-windows.md) adım 1. Sürüm sabitlemiyoruz.

### 2. Eklentiyi kur, RPC sunucusunu başlat (3 dk)

Kaynak: `docs/installation.md`.

1. `git clone https://github.com/neka-nat/freecad-mcp.git`
2. `addon\FreeCADMCP` klasörünü FreeCAD'in kullanıcı `Mod` klasörüne kopyala. Belge Windows için
   `%APPDATA%\FreeCAD\v1-1\Mod\` (FreeCAD 1.1) ve `%APPDATA%\FreeCAD\Mod\` (eski sürümsüz kurulum) yazar.
   Senin sürümünde doğru yolu FreeCAD'in Python konsolu verir (**View → Panels → Python console**):
   `import os; print(os.path.join(FreeCAD.getUserAppDataDir(), "Mod"))`
3. Sonuç: `...\Mod\FreeCADMCP\InitGui.py` var olmalı.
4. FreeCAD'i yeniden aç, tezgâh listesinden **MCP Addon** seç, **FreeCAD MCP** araç çubuğunda
   **Start RPC Server** bas. Report View'da `127.0.0.1:9875` görmelisin.

### 3. MCP'yi ajanına bağla (2 dk)

Bu hub'da üç aracın dosyası üretilir: `programs/freecad/mcp.json` içinde `"status": "active"` olunca
`python tools/sync.py` `.mcp.json`, `.codex/config.toml` ve `.agents/mcp_config.json` dosyalarını yazar.
Bu dosyaları elle düzenleme (AGENTS.md kural 4). Şu an durum `stub`. Kendi bilgisayarında denemek için
`mcp.json` içinde `stub` yerine `active` yaz, `python tools/sync.py` çalıştır, değişikliği commit etme.
Testi geçersen yayına haber ver: o zaman depoda da `active` yapılır.

Sync'in yazdığı biçim (kaynak: bu hubın `tools/sync.py`; komut ve argüman freecad-mcp README'den):

Claude Code, `.mcp.json`:

```json
{
  "mcpServers": {
    "freecad": {
      "command": "uvx",
      "args": ["freecad-mcp"],
      "type": "stdio"
    }
  }
}
```

Codex, `.codex/config.toml`:

```toml
[mcp_servers.freecad]
command = "uvx"
args = ["freecad-mcp"]
```

Antigravity, `.agents/mcp_config.json`:

```json
{
  "mcpServers": {
    "freecad": {
      "command": "uvx",
      "args": ["freecad-mcp"]
    }
  }
}
```

Token azaltmak istersen `args` listesine `"--only-text-feedback"` ekle (kaynak: `docs/configuration.md`).
Ajan aracını yeniden başlat.

### 4. Bağlantı kontrolü (1 dk)

Sunucunun kendi durum aracı `get_rpc_status` (kaynak: `docs/tools.md`). Ajana yaz:

```text
FreeCAD MCP'de get_rpc_status aracını çağır ve sonucu olduğu gibi göster.
```

Beklenen: dinleyici `running`, GUI dağıtımı `healthy`, `version_check` ok (durum adları: `docs/execution.md`).
MCP aracı olarak ayrı bir "ping" yok; `ping()` yalnız XML-RPC tarafında var ve PowerShell kontrolünde kullanılır
([install-windows.md](install-windows.md), "Kurulumu doğrula").

### 5. Parça kur ve ölç (3 dk)

Ajana şu istemi yapıştır:

```text
FreeCAD MCP ile şu parçayı kur ve ölç. Birim mm.
1. create_document ile "SmokeTest" belgesi aç.
2. create_object: Part::Box "Block", Length 40, Width 30, Height 10.
3. create_object: Part::Cylinder "Hole", Radius 4, Height 12,
   Placement Base x 20, y 15, z -1 (delik bloğun iki yüzünden de taşsın).
4. create_object: Part::Cut "Plate", Base "Block", Tool "Hole".
5. execute_code ile, include_screenshot false, şunu çalıştır ve çıktıyı aynen göster:
   s = App.getDocument("SmokeTest").getObject("Plate").Shape
   bb = s.BoundBox
   print(s.isValid(), len(s.Solids), round(s.Volume, 3))
   print(round(bb.XLength, 3), round(bb.YLength, 3), round(bb.ZLength, 3))
6. Ölçtüğün değerleri şu beklentiyle karşılaştır: hacim 11497.345 mm³,
   sınır kutusu 40 x 30 x 10 mm, 1 katı, geçerli. Her satıra GEÇTİ ya da KALDI yaz.
Ölçmediğin hiçbir sayıyı yazma.
```

Kaynaklar: araç adları ve `Base` / `Tool` bağlantısı `docs/tools.md` ve `server.py` içindeki `create_object`
örneğinden; `Length`, `Width`, `Height`, `Radius` ve yerleşimler FreeCAD wiki
[Part Box](https://wiki.freecad.org/Part_Box), [Part Cylinder](https://wiki.freecad.org/Part_Cylinder);
`Volume`, `Solids`, `isValid` [TopoShape API](https://wiki.freecad.org/TopoShape_API); `XLength` vb. FreeCAD kaynak
kodu `src/Base/BoundBox.pyi`. Kutu köşesi orijinde, X boyunca 40, Y boyunca 30 uzar; silindirin alt yüz merkezi
yerleşim noktasındadır, bu yüzden (20, 15) blok ortasıdır.

Beklenen çıktı (hesap, ölçülmedi):

```text
True 1 11497.345
40.0 30.0 10.0
```

## Hata nasıl görünür

| Belirti | Neden | Çözüm |
|---|---|---|
| Araç bağlantı hatası verir, `Test-NetConnection` başarısız | FreeCAD kapalı ya da **Start RPC Server** basılmadı | FreeCAD'i aç, MCP Addon tezgâhında sunucuyu başlat; istersen **Auto-Start Server** işaretle |
| MCP Addon tezgâhı yok | eklenti yanlış klasörde ya da iç içe | `Mod\FreeCADMCP\InitGui.py` olmalı; Report view'da hatayı oku |
| Ajan freecad araçlarını hiç görmüyor | `uv` yok ya da MCP tanımı yüklenmedi | `uvx freecad-mcp --help` dene; uv kur ([install-windows.md](install-windows.md) adım 2); ajan aracını yeniden başlat |
| `EFTYPE` / `uv_spawn` | bazı Windows istemcilerinde bildirilen başlatma sorunu | `["cmd", "/c", "freecad-mcp"]` geçici çözümü, bkz. `docs/installation.md` |
| Hacim 12000 çıkıyor | kesme olmadı ya da silindir bloğu ıskaladı | `get_object` ile `Hole` yerleşimini oku, (20, 15, -1) olmalı |
| `SCRIPT_BUSY` | başka bir betik çalışıyor | bitince yeniden dene (kaynak: `docs/execution.md`) |
| Cevap sürüm uyarısıyla başlıyor | eklenti ve paket farklı sürümde | uyarının dediği tarafı güncelle, FreeCAD'i yeniden başlat |

## Sonuç kaydı

Testi geçen ilk kişi şu satırı doldursun ve en üstteki kutuyu işaretlesin:

| Tarih | Kim | Windows | FreeCAD | freecad-mcp | Ajan aracı | Hacim | Sınır kutusu | Sonuç |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |
