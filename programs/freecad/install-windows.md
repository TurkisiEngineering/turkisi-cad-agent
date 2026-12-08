# FreeCAD · Windows kurulumu

> Durum: taslak (draft). Kaynak: [neka-nat/freecad-mcp](https://github.com/neka-nat/freecad-mcp) `docs/installation.md`,
> `docs/configuration.md` ve FreeCAD'in resmî belgeleri. **Bu makinede denenmedi** (FreeCAD kurulu değildi, 8 Aralık 2026).
>
> Doğrulama kaydı: [ ] ilk öğrenci ya da canlı yayın bu sayfayı baştan sona uyguladı ve çalıştı.
> Tarih, FreeCAD sürümü, freecad-mcp sürümü: `____`

Amaç: FreeCAD'i, FreeCADMCP eklentisini ve `freecad-mcp` MCP sunucusunu Windows'ta kurmak.

## Gerekenler

| Ne | Neden | Kaynak |
|---|---|---|
| FreeCAD | CAD programının kendisi | [freecad.org/downloads.php](https://www.freecad.org/downloads.php) |
| uv / uvx | MCP sunucusunu `uvx freecad-mcp` ile başlatır | freecad-mcp `README.md`, [uv belgeleri](https://docs.astral.sh/uv/getting-started/installation/) |
| Python 3.12 ya da üstü | MCP sunucusu bunu ister; uv ya da ayrı bir kurulum sağlar | freecad-mcp `docs/installation.md` |
| git (önerilir) | eklentiyi almak için `git clone` | freecad-mcp `docs/installation.md` |
| Bir ajan aracı | Claude Code, Codex ya da Antigravity | bu hub, `README.md` |

İki parça ayrı Python ortamında çalışır: eklenti FreeCAD'in kendi Python'u ile (3.11 olabilir), MCP sunucusu
3.12 ve üstü ile. `freecad-mcp` paketini FreeCAD'in Python'una kurma (kaynak: `docs/installation.md`).

## Kurulum adımları

### 1. FreeCAD

Resmî indirme sayfasından Windows "64-bit Installer" dosyasını indir ve çift tıkla:
[https://www.freecad.org/downloads.php](https://www.freecad.org/downloads.php). Kurulum yolları ve sessiz kurulum
için: [Installing on Windows](https://wiki.freecad.org/Installing_on_Windows).

Sürüm notu: Görev tanımında "1.1.x" yazıyordu, ama 8 Aralık 2026'da indirme sayfası **26.3** (3 Aralık 2026) gösteriyor.
FreeCAD'in sürüm notu: "26.3 follows 1.1: nothing was skipped" (kaynak:
[GitHub release 26.3](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3)). Aynı not "start with a fresh
configuration" önerir. freecad-mcp belgeleri 26.3'ü henüz anmıyor.

### 2. uv

uv belgesindeki Windows komutlarından biri (kaynak: [docs.astral.sh/uv](https://docs.astral.sh/uv/getting-started/installation/)):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

ya da

```powershell
winget install --id=astral-sh.uv  -e
```

Yeni bir terminal aç. MCP sunucusunun başladığını şu komutla görürsün (kaynak: `docs/installation.md`,
"Windows client launch troubleshooting"):

```powershell
uvx freecad-mcp --help
```

### 3. Eklentiyi al

```powershell
git clone https://github.com/neka-nat/freecad-mcp.git
cd freecad-mcp
```

git yoksa GitHub sayfasındaki "Code · Download ZIP" de aynı dosyaları verir (bu GitHub'ın kendi seçeneği,
freecad-mcp belgesinde yazmıyor).

### 4. Eklentiyi Mod klasörüne kopyala

Kopyalanacak klasör: `addon\FreeCADMCP`. Sonuç `Mod\FreeCADMCP` olmalı ve içinde doğrudan `InitGui.py` bulunmalı
(kaynak: `docs/installation.md`). Bütün repoyu `Mod` içine kopyalama, ikinci bir `FreeCADMCP` katmanı açma.

Belgedeki Windows tablosu:

| Kurulum | Klasör |
|---|---|
| Windows, FreeCAD 1.1 | `%APPDATA%\FreeCAD\v1-1\Mod\` |
| Windows, eski sürümsüz kurulumlar | `%APPDATA%\FreeCAD\Mod\` |

**FreeCAD 26.3 için klasör: bilinmiyor, yayında bakılacak.** Belge yalnız 1.1'i yazıyor. İki okuma var:
26.3 de sürüme özel bir klasör kullanıyor olabilir ya da yukarıdakilerden biri geçerlidir. Tahmin etme;
doğru yolu FreeCAD'e sor. FreeCAD'de **View → Panels → Python console** aç ve şunu çalıştır (kaynak:
`docs/installation.md`):

```python
import os
print(os.path.join(FreeCAD.getUserAppDataDir(), "Mod"))
```

Çıkan klasöre `FreeCADMCP` klasörünü kopyala. Klasör yoksa oluştur. Explorer ile ya da PowerShell ile
(yolu Python konsolunun yazdığı yolla değiştir):

```powershell
New-Item -ItemType Directory -Force "<Python konsolunun yazdığı Mod yolu>"
Copy-Item -Recurse addon\FreeCADMCP "<Python konsolunun yazdığı Mod yolu>"
```

Kontrol: `<Mod yolu>\FreeCADMCP\InitGui.py` dosyası var mı?

### 5. RPC sunucusunu başlat

1. FreeCAD'i kapatıp yeniden aç.
2. Tezgâh (workbench) listesinden **MCP Addon** seç.
3. **FreeCAD MCP** araç çubuğunda **Start RPC Server** düğmesine bas.
4. Durum çubuğunda ve Report View'da dinlenen adres, port ve FreeCAD süreç numarası yazar. Varsayılan adres
   `127.0.0.1:9875`.

Kaynak: `docs/installation.md`, "Start the RPC server". Sunucu her açılışta elle başlatılır. Otomatik başlatmak için
**FreeCAD MCP** menüsünde **Auto-Start Server** işaretlenir; ayar `freecad_mcp_settings.json` dosyasına yazılır
(kaynak: `docs/configuration.md`).

## MCP bağlantısı

MCP sunucusunu ajan aracı başlatır, stdio üzerinden konuşur. Komut: `uvx freecad-mcp` (kaynak: README).
Bu hub'da tanım [mcp.json](mcp.json) içinde durur. `"status": "active"` olunca `python tools/sync.py` üç aracın
dosyasını yazar: `.mcp.json`, `.codex/config.toml`, `.agents/mcp_config.json`. Şu an `stub`: kendi bilgisayarında denemek
için [smoke-test.md](smoke-test.md) adım 3'e bak (üretilen dosyalar elle düzenlenmez).

Seçenekler (kaynak: `docs/configuration.md`, `src/freecad_mcp/server.py`):

| Seçenek | Ne yapar |
|---|---|
| `--only-text-feedback` | isteğe bağlı ekran görüntülerini kapatır, token azalır |
| `--host <IPv4 ya da ad>` | başka makinedeki FreeCAD'e bağlanır (varsayılan `localhost`); kullanma, bu hub yalnız localhost |
| `--restricted` | Python araçlarını kapatır; eklentide de ayar gerekir, bkz. `docs/restricted-mode.md` |
| `--freecadcmd "<yol>"` | `execute_code_headless` için `FreeCADCmd.exe` yolu |

## Kurulumu doğrula

PowerShell'de port açık mı (kaynak: `docs/installation.md`, "Verify the connection on Windows"):

```powershell
Test-NetConnection -ComputerName 127.0.0.1 -Port 9875
```

Bu yalnız bir şeyin dinlediğini gösterir. FreeCAD'in XML-RPC sunucusu olduğunu görmek için belge, dışarıdaki bir
Python 3.12 ile şunu verir (`ping()` `True` yazmalı):

```powershell
py -3.12 -c "import socket, xmlrpc.client; socket.setdefaulttimeout(5); s = xmlrpc.client.ServerProxy('http://127.0.0.1:9875'); print(s.ping()); print(s.get_rpc_status())"
```

Aynı kontrol bu hub'da betik olarak da var: `python skills/cad-freecad/scripts/rpc_check.py` (yalnız standart
kütüphane; FreeCAD'siz bu makinede yalnız "bağlanamadı" yolu denendi).

Son olarak ajanından küçük bir `Part::Box` istemesini iste; kutu FreeCAD'de görünmeli, `list_documents` ve
`get_objects` onu döndürmeli (kaynak: `docs/installation.md`, "Connect an MCP client"). Tam test:
[smoke-test.md](smoke-test.md).

## Sık karşılaşılan sorunlar

| Belirti | Neden ve çözüm | Kaynak |
|---|---|---|
| MCP Addon tezgâhı listede yok | klasör yanlış ya da iç içe; `Mod\FreeCADMCP\InitGui.py` olmalı. **View → Panels → Report view** içinde içe aktarma hatasına bak | `docs/installation.md` |
| Start RPC Server hata veriyor | Report View hatayı yazar (ör. adres kullanımda); nedeni düzeltip yeniden dene | `docs/installation.md` |
| Port açık ama RPC kontrolü başarısız | 9875'i başka bir süreç kullanıyor olabilir | `docs/installation.md` |
| Araç cevabı bir sürüm uyarısıyla başlıyor | eklenti ile paket ayrı güncellenir; uyarı hangisinin güncelleneceğini söyler, `get_rpc_status` içinde `version_check`. Eklentiyi güncelledikten sonra FreeCAD'i yeniden başlat | `docs/installation.md` |
| İstemci `EFTYPE` / `uv_spawn` diyor | bazı Windows istemcilerinde görülür; bildirilen geçici çözüm komutu `cmd` üzerinden başlatmak: `["cmd", "/c", "freecad-mcp"]` (gerekirse `freecad-mcp.exe` tam yolu). Herkes için gerekli değil | `docs/installation.md`, [issue 140](https://github.com/neka-nat/freecad-mcp/issues/140) |
| HTTP/SSE istemcisini 9875'e bağladım, çalışmıyor | 9875 eklentinin XML-RPC portu, MCP portu değil; MCP stdio ile başlatılır | `docs/installation.md` |
| `uvx` bulunamadı | uv kurulu değil ya da terminal yeniden açılmadı; adım 2 | uv belgeleri |

Açık: FreeCAD 26.3'ün kullanıcı Mod klasörü ve paketlediği Python sürümü bu makinede görülemedi; yayında
`FreeCAD.getUserAppDataDir()` çıktısıyla bu sayfaya yazılacak. FreeCAD Addon Manager içinde freecad-mcp olup
olmadığını kaynak belgeler söylemiyor.
