# Fusion 360 · duman testi

> Durum: taslak. **Kaynak: fusion360-mcp-server README, `AGENTS.md`, `src/fusion360_mcp/tools.py`,
> `addon/server/command_handler.py` (commit `19b9f1e`), bu makinede denenmedi.**
> Testi ilk geçiren öğrenci ya da canlı yayın en alttaki "Doğrulama kaydı" tablosunu doldurur; ancak o
> zaman `mcp.json` `"status": "active"` yapılır.

Amaç: 5 ile 10 dakikada ajanın Fusion'a bağlandığını, basit bir parça kurduğunu ve onu **ölçtüğünü** görmek.

## 1. Fusion kurulu ve oturum açık

Fusion 360 kurulu olsun, Autodesk hesabınla oturum aç: [ürün sayfası](https://www.autodesk.com/products/fusion-360).
Fusion'da yeni, boş bir tasarım aç. Açık tasarım yoksa araçlar `NO_ACTIVE_DESIGN` hatası verir
(kaynak: `addon/server/hints.py`).

## 2. Eklentiyi kur ve çalıştır

Kaynak: README "1. Install the Fusion 360 Add-in". Ayrıntı: [install-windows.md](install-windows.md).

```powershell
git clone https://github.com/faust-machines/fusion360-mcp-server.git
cd fusion360-mcp-server
Copy-Item -Recurse addon "$env:APPDATA\Autodesk\Autodesk Fusion 360\API\AddIns\Fusion360MCP"
```

Fusion'da: **Shift+S → Add-Ins → Fusion360MCP → Run**. TEXT COMMANDS penceresinde beklenen satır:

```
[MCP] Server listening on localhost:9876
```

## 3. MCP'yi ajanına bağla

Komut her araçta aynı: `uvx fusion360-mcp-server --mode socket` (README). Hub'ın kendi ayar dosyaları
(`.mcp.json`, `.codex/config.toml`, `.agents/mcp_config.json`) üretilir, elle düzenlenmez. Bu hub'da
`programs/fusion360/mcp.json` `"status": "active"` olunca `python tools/sync.py` üçünü birlikte yazar.
O güne kadar sunucuyu kendi kullanıcı ayarına ekle:

**Claude Code** (README'deki satır):

```
claude mcp add fusion360 -- uvx fusion360-mcp-server --mode socket
```

Eşdeğer `.mcp.json` (sync'in ürettiği biçim, `tools/sync.py`):

```json
{
  "mcpServers": {
    "fusion360": {
      "command": "uvx",
      "args": ["fusion360-mcp-server", "--mode", "socket"],
      "type": "stdio"
    }
  }
}
```

**Codex** (`.codex/config.toml`, sync'in ürettiği biçim):

```toml
[mcp_servers.fusion360]
command = "uvx"
args = ["fusion360-mcp-server", "--mode", "socket"]
```

**Antigravity** (`.agents/mcp_config.json`, sync'in ürettiği biçim):

```json
{
  "mcpServers": {
    "fusion360": {
      "command": "uvx",
      "args": ["fusion360-mcp-server", "--mode", "socket"]
    }
  }
}
```

Ayarı ekledikten sonra ajanı yeniden başlat ki sunucuyu görsün.

## 4. ping

Ajana yaz: "fusion360 MCP'nin `ping` aracını çağır." README'ye göre beklenen yanıt:

```
{"ok": true, "status": "pong"}
```

İstemci bunu `**ping** OK` ve `status: pong` satırları olarak gösterebilir (kaynak: `server.py` içindeki
`_format_result`). `ping` Fusion API'ye dokunmaz; yalnız bağlantıyı gösterir (README).

## 5. İlk parça: ölçerek

Test parçası: **40 x 30 x 10 mm blok, ortasında Ø8 mm boydan boya delik.** Araçlar santimetre alır
(README "Notes"), bu yüzden sayılar cm'ye çevrilir.

### Ajana verilecek istem

```
Fusion 360 ile çalışıyoruz (skill: cad-fusion360). Bütün araç uzunlukları santimetre.
Her çağrıda tek işlem yap, her değişiklikten sonra sonucu oku.
1. get_design_type çağır, sonucu yaz.
2. create_sketch plane=xy.
3. draw_rectangle width=4.0 height=3.0 origin_x=0 origin_y=0.
4. extrude height=1.0 operation=new_body direction=positive.
5. get_scene_info ile yeni gövdenin adını oku, rename_body ile adını "blok" yap.
6. create_hole body_name=blok diameter=0.8 depth=1.5 face_selection=top center_x=2.0 center_y=1.5.
7. get_bounding_box name=blok ve get_physical_properties body_name=blok accuracy=high çağır.
8. Ölçülen bbox size ve hacmi şu beklenenlerle karşılaştır, tabloyla raporla:
   size [4.0, 3.0, 1.0] cm, hacim 11.497 cm³ (11497 mm³). Fark 0.01 cm³'ten büyükse "geçmedi" de.
Bir çağrı TIMEOUT verirse tekrar etmeden önce get_scene_info ile ne uygulandığına bak.
```

Neden böyle:

- `draw_rectangle` köşeden çizer: `origin` bir köşe, karşı köşe `origin + (width, height)`
  (kaynak: `command_handler.py` `draw_rectangle`). Blok X 0 ile 4, Y 0 ile 3 cm arasında durur,
  merkez (2.0, 1.5).
- `create_hole` çapı alır (yarıçapı değil), `center_x` / `center_y` model koordinatıdır, `face_selection=top`
  en üstteki yatay yüzü seçer (kaynak: `tools.py`, `command_handler.py` `create_hole`).
- Derinlik kalınlıktan büyük verildi (1.5 > 1.0 cm), delik kesin boydan boya geçsin diye. Fusion delik
  derinliğini uç konisi dahil mi ölçüyor: bilinmiyor, yayında bakılacak. Hacim ölçümü bunu zaten yakalar.

### Beklenen ölçümler (hesap)

| Büyüklük | Hesap | mm | cm (araç birimi) |
|---|---|---|---|
| Blok hacmi | 40 · 30 · 10 | 12000 mm³ | 12.000 cm³ |
| Delik hacmi | π · 4² · 10 | 502.65 mm³ | 0.50265 cm³ |
| **Parça hacmi** | 12000 − 502.65 | **11497.35 mm³** | **11.4973 cm³** |
| **Bbox size** | X, Y, Z | **40, 30, 10 mm** | **[4.0, 3.0, 1.0]** |
| Bbox min / max | extrude +Z yönüne giderse | (0,0,0) / (40,30,10) | [0,0,0] / [4,3,1] |

`get_physical_properties` hacmi Fusion'ın iç birimiyle döner; uzunluk cm olduğu için hacmin cm³ olması
beklenir (Autodesk [Basic Concepts](https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/BasicConcepts_UM.htm)
uzunlukları cm verir). Açık: hacim biriminin cm³ olduğu ilk ölçümde teyit edilecek. Ölçülen 11497 çıkarsa
birim mm³, 11.497 çıkarsa cm³.

Extrude'un `positive` yönü XY eskizinde +Z'ye mi gider: kaynakta açıkça yazmıyor. `size` belirleyicidir;
min / max'ı ölçülen değerle yaz.

## 6. Hata nasıl görünür, nasıl düzelir

| Durum | Ne görürsün | Düzeltme | Kaynak |
|---|---|---|---|
| Fusion kapalı ya da eklenti çalışmıyor | `Not connected to Fusion 360. Make sure the add-in is running.` ya da "Make sure Fusion 360 is running and the Fusion360MCP add-in is started." | Fusion'ı aç, Shift+S → Add-Ins → Fusion360MCP → Run | `connection.py`, `server.py` |
| Tasarım açık değil | `NO_ACTIVE_DESIGN` | Fusion'da bir tasarım aç | `hints.py` |
| uv yok | ajan sunucuyu başlatamaz, terminalde `uvx` tanınmaz | uv'yi kur ([install-windows.md](install-windows.md)), ajanı yeniden başlat | uv belgesi |
| 9876 portu dolu | TEXT COMMANDS'ta `[MCP] Bind failed: ...`, "listening" satırı gelmez | portu tutan programı kapat; ya da Fusion'ı başlatmadan önce ve MCP tarafında aynı `FUSION_MCP_PORT` değerini ver | `socket_server.py`, `Fusion360MCP.py`, `connection.py` |
| Komut 30 s'yi aştı | `TIMEOUT` | tekrar etme; önce `get_scene_info`, sonra karar ver | README "Notes" |

Bağlantıyı Fusion'sız denemek için README'nin mock modu var: `uvx fusion360-mcp-server --mode mock` sahte
veri döner, her yanıtta `"mode": "mock"` bulunur. Mock'ta `ping` geçiyor ama socket'te geçmiyorsa sorun
Fusion tarafındadır.

Hub'daki tanı betiği (yalnız okur, hiçbir şey kurmaz): `python skills/cad-fusion360/scripts/check_addin.py`
9876 portuna bağlanıp eklentiye `ping` gönderir.

## 7. Kaldırma

Kaynak: README "Uninstalling".

1. `fusion360` girdisini MCP istemcinin ayarından sil (Claude Code'da `claude mcp remove fusion360`;
   bu satır Claude Code'un kendi komutu, README'de yok).
2. Fusion'da eklentiyi durdur: Shift+S → Add-Ins → Fusion360MCP → Stop.
3. `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\Fusion360MCP` klasörünü sil.

## Doğrulama kaydı

| Tarih | Kim | Fusion sürümü | ping | bbox size (cm) | hacim | Geçti |
|---|---|---|---|---|---|---|
|  |  |  |  |  |  | [ ] |
