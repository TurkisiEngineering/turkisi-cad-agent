# build123d · Windows kurulumu

Durum: taslak (draft). Her komutun yanında iki işaretten biri var: "bu makinede denendi (8 Aralık 2026)" ya da
"kaynak: ..., bu makinede denenmedi".

Deneme makinesi: Windows 11, uv 0.11.12, Python 3.13.13, build123d 0.13.0 (pip ile önceden kurulu), git.

## Gerekenler

| Ne | Neden | Hangi yol |
|---|---|---|
| uv | MCP sunucusunu indirip çalıştırır, kendi Python 3.12'sini getirir | MCP |
| Python 3.11 ile 3.14 arası + build123d | düz betik yolu ve `measure.py` | Python |
| İnternet (ilk çalıştırmada) | uv yaklaşık 100 paket indirir | MCP |

MCP yolu için ayrı Python ya da build123d kurman gerekmez: uv hepsini kendi önbelleğine kurar.

## Kurulum adımları

### 1. uv

PowerShell'de:

```
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

kaynak: https://github.com/astral-sh/uv README ("On Windows"), bu makinede denenmedi (uv zaten kuruluydu).

Yeni bir terminal aç ve kontrol et:

```
uv --version
```

bu makinede denendi (8 Aralık 2026). Çıktı: `uv 0.11.12 (63c5f57d3 2026-05-08 x86_64-pc-windows-msvc)`.
Senin sürüm numaran farklı olabilir; önemli olan komutun bulunması.

### 2. build123d-mcp (MCP yolu)

```
uv tool run --python 3.12 build123d-mcp@latest --version
```

bu makinede denendi (8 Aralık 2026). İlk çalıştırma 99 paket kurdu (vtk, scipy, cadquery-ocp-novtk gibi büyük
paketler dahil) ve 54 saniye sürdü. Son satır:

```
build123d-mcp 0.3.91
```

Bu komut aynı zamanda önbelleği ısıtır: ajan sunucuyu sonra başlattığında indirme beklemez (ikinci başlatmada
`initialize` yanıtı 3,5 saniyede geldi).

### 3. build123d (Python yolu, isteğe bağlı)

```
pip install build123d
```

kaynak: https://github.com/gumyr/build123d README ("Installation"), bu makinede denenmedi (build123d 0.13.0 önceden
kuruluydu). Kontrol:

```
python -c "import build123d; print(build123d.__version__)"
```

bu makinede denendi (8 Aralık 2026). Çıktı: `0.13.0`. Bugün `pip install` yapan öğrenci büyük olasılıkla 0.14.0 alır
(build123d'nin son sürümü v0.14.0); örnekler 0.13.0 ile denendi.

## MCP ya da Python bağlantısı

Ajan araçlarına bağlama adımları: [smoke-test.md](smoke-test.md), adım 2. Bu hub'da elle yapılandırma gerekmez:
`programs/build123d/mcp.json` `"status": "active"` olduğu için `python tools/sync.py` `.mcp.json`,
`.codex/config.toml` ve `.agents/mcp_config.json` dosyalarına `build123d` sunucusunu yazar.

## Kurulumu doğrula

[smoke-test.md](smoke-test.md) içindeki 5 dakikalık testi yap. Bağlandıktan sonra ajandan `health_check` aracını
çağırmasını iste; bu makinede çıktı `render_png`, `render_svg`, `export_step`, `export_stl` için `"ok": true` ve
genel `"ok": true` idi (8 Aralık 2026).

## Sık karşılaşılan sorunlar

| Belirti | Neden | Çözüm |
|---|---|---|
| `uv` tanınmıyor | uv kurulduktan sonra terminal yenilenmedi | yeni terminal aç; olmazsa uv kurulumunu tekrarla |
| Ajan sunucuyu başlatırken zaman aşımı | ilk çalıştırma paketleri indiriyor (bu makinede 54 s) | önce adım 2'deki `--version` komutunu bir kez çalıştır, sonra ajanı yeniden başlat |
| Python betiğinde `UnicodeEncodeError: 'charmap' codec` | Windows konsolu cp1252, Türkçe harf basılamıyor | betikte `sys.stdout.reconfigure(encoding="utf-8")` ya da ortam değişkeni `PYTHONUTF8=1` (cmd: `set PYTHONUTF8=1`, PowerShell: `$env:PYTHONUTF8=1`); ayrıntı [known-traps.md](known-traps.md) |
| `ModuleNotFoundError: build123d` | Python yolu için build123d kurulu değil ya da başka Python çalışıyor | `python -c "import sys; print(sys.executable)"` ile hangi Python olduğuna bak, oraya kur |

Açık: kurumsal proxy arkasında uv indirmesi, Windows 10: bilinmiyor, yayında bakılacak.
