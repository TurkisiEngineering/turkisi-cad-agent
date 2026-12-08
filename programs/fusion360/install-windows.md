# Fusion 360 · Windows kurulumu

> Durum: taslak. **Kaynak: fusion360-mcp-server README (commit `19b9f1e`), bu makinede denenmedi.**
> Her adımın yanında kaynağı yazıyor. Kurulumu ilk tamamlayan öğrenci ya da canlı yayın aşağıdaki
> "Doğrulama kaydı" tablosunu doldurur.

Amaç: Fusion 360'ı, Fusion360MCP eklentisini ve MCP sunucusunu Windows'ta kurup ajana bağlamak.

## Gerekenler

Kaynak: README "Prerequisites".

| Gereken | Nereden | Not |
|---|---|---|
| Autodesk Fusion 360 | [ürün sayfası](https://www.autodesk.com/products/fusion-360) | kurulu ve oturum açılmış olmalı |
| uv | [docs.astral.sh/uv](https://docs.astral.sh/uv/) | `uvx` komutu uv ile gelir |
| MCP istemcisi | Claude Code, Codex, Antigravity | README "Claude Code, OpenCode, Codex, Cursor" sayar |
| git | eklenti klasörünü almak için | README `addon` klasörünü repo kökünden kopyalar |

Python ayrıca kurulmaz: paket `requires-python = ">=3.10"` ister, `uvx` uygun Python'ı kendisi getirir
(kaynak: `pyproject.toml`; uv'nin Python indirme davranışı uv belgesindedir). Açık: Python'u olmayan bir
makinede ilk `uvx` çalıştırması yayında gözlenecek.

## Kurulum adımları

### 1. uv

Kaynak: [uv kurulum sayfası](https://docs.astral.sh/uv/getting-started/installation/). İkisinden biri:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

```powershell
winget install --id=astral-sh.uv  -e
```

Yeni bir terminal aç, `uv --version` ile kontrol et.

### 2. Eklentiyi Fusion'ın AddIns klasörüne kopyala

Kaynak: README "1. Install the Fusion 360 Add-in", Windows (PowerShell) satırı.

```powershell
git clone https://github.com/faust-machines/fusion360-mcp-server.git
cd fusion360-mcp-server
Copy-Item -Recurse addon "$env:APPDATA\Autodesk\Autodesk Fusion 360\API\AddIns\Fusion360MCP"
```

Hedef klasör: `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\Fusion360MCP`. İçinde
`Fusion360MCP.py`, `Fusion360MCP.manifest` ve `server\` olmalı (kaynak: repodaki `addon/` klasörü).

README'deki "Quick install" (`./scripts/install-addon.sh`) bir bash betiğidir ve symlink kurar; geliştirici
içindir. Bu derste PowerShell'deki `Copy-Item` yolunu kullanıyoruz.

### 3. Eklentiyi Fusion içinde çalıştır

Kaynak: README.

1. Fusion'ı aç, bir tasarım açık olsun.
2. **Shift+S** → **Add-Ins** sekmesi → **Fusion360MCP** → **Run**.
3. TEXT COMMANDS penceresinde şu satırı gör:

```
[MCP] Server listening on localhost:9876
```

Eklentinin manifest'inde `"runOnStartup": false` var: Fusion her açıldığında eklentiyi yeniden **Run** etmen
gerekir (kaynak: `addon/Fusion360MCP.manifest`). Açık: Add-Ins penceresindeki "Run on Startup" kutusunun
bu ayarı değiştirip değiştirmediği yayında bakılacak.

Eklenti ayrıca `%USERPROFILE%\fusion360mcp.log` dosyasına log yazar (README `~/fusion360mcp.log`;
Windows karşılığı `addon/server/__init__.py` içindeki `os.path.expanduser("~")`).

## MCP ya da Python bağlantısı

Sunucu PyPI'dadır, sunucu için repoyu klonlamak gerekmez (README "2. Connect your MCP client"). Komut:

```
uvx fusion360-mcp-server --mode socket
```

Her ajana nasıl bağlanacağı: [smoke-test.md](smoke-test.md) adım 3. Bu hub'da `programs/fusion360/mcp.json`
`"status": "active"` olduğunda `python tools/sync.py` üç aracın ayarını (`.mcp.json`, `.codex/config.toml`,
`.agents/mcp_config.json`) birlikte yazar. Şu an durum `stub`, yani sync bu sunucuyu yazmaz; elle eklersin.

## Kurulumu doğrula

Ajandan `ping` aracını çağır. README'ye göre beklenen yanıt `{"ok": true, "status": "pong"}`.
Ayrıntı ve ilk ölçülü parça: [smoke-test.md](smoke-test.md).

## Sık karşılaşılan sorunlar

| Belirti | Neden | Çözüm | Kaynak |
|---|---|---|---|
| "Not connected to Fusion 360" | eklenti çalışmıyor | Shift+S → Add-Ins → Fusion360MCP → Run | `AGENTS.md` Troubleshooting, `connection.py` |
| Komutlar zaman aşımına uğruyor | Fusion ana iş parçacığı meşgul (açık diyalog, ağır hesap) | diyaloğu kapat, `get_scene_info` ile durumu oku | `AGENTS.md` |
| Log'da `[MCP] Bind failed` | 9876 portu dolu | portu tutan programı kapat ya da iki tarafta da `FUSION_MCP_PORT` ver | `socket_server.py`, `Fusion360MCP.py`, `connection.py` |
| `uvx` bulunamadı | uv kurulu değil ya da terminal eski | uv'yi kur, yeni terminal aç | uv belgesi |

Ayrıntı: [known-traps.md](known-traps.md).

## Kaldırma

Kaynak: README "Uninstalling".

1. `fusion360` girdisini MCP istemcinin ayarından sil.
2. Fusion'da eklentiyi durdur: Shift+S → Add-Ins → Fusion360MCP → **Stop**.
3. Eklenti klasörünü Fusion'ın AddIns klasöründen sil:
   `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\Fusion360MCP`.

## Doğrulama kaydı

| Tarih | Kim | Windows | Fusion sürümü | uv sürümü | Adımlar 1 ile 3 geçti mi | Not |
|---|---|---|---|---|---|---|
|  |  |  |  |  | [ ] |  |
