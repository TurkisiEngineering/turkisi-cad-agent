# build123d · duman testi

Durum: taslak (draft). Süre: yaklaşık 5 dakika (ilk indirme 1 dakika kadar).

## Amaç

Kurulumdan sonra ajanın build123d ile basit bir parçayı kurup **ölçebildiğini** görmek. Parça ölçülmeden test geçmiş sayılmaz.

## Test parçası

40 x 30 x 10 mm blok, ortasında boydan boya Ø8 delik.

Beklenen hacim (elle hesap):

```
blok  = 40 * 30 * 10            = 12000 mm3
delik = pi * 4^2 * 10           =   502.6548 mm3
hacim = 12000 - 502.6548        = 11497.3452 mm3
```

Beklenen sınır kutusu: 40 x 30 x 10 mm. Tek katı, geçerli. Bu makinede build123d 0.13.0 ile ölçülen:
hacim **11497.3452 mm3**, kutu **40.000 x 30.000 x 10.000 mm**, `is_valid` True, 1 katı, 7 yüz
(8 Aralık 2026, hem düz Python hem MCP `measure` aynı sayıyı verdi).

## Adımlar

### 1. Kurulu mu (1 dakika)

```
uv --version
uv tool run --python 3.12 build123d-mcp@latest --version
```

bu makinede denendi (8 Aralık 2026). Beklenen: `uv 0.x.y ...` ve son satırda `build123d-mcp 0.3.91` (ya da daha yeni).
İlk sefer paketleri indirir; bekle.

Python yolu için ayrıca:

```
python -c "import build123d; print(build123d.__version__)"
```

bu makinede denendi (8 Aralık 2026). Çıktı: `0.13.0`.

### 2. MCP'yi ajana bağla (1 dakika)

**Bu hub'da:** `programs/build123d/mcp.json` `"status": "active"` olduğu için `python tools/sync.py` aşağıdaki üç
dosyayı kendisi yazar. Elle bir şey ekleme; klasörü ajanında açman yeter. Aşağıdaki parçalar başka bir projede elle
kurmak isteyenler içindir.

Claude Code, proje kökünde `.mcp.json`:

```json
{
  "mcpServers": {
    "build123d": {
      "command": "uv",
      "args": ["tool", "run", "--python", "3.12", "build123d-mcp@latest"]
    }
  }
}
```

kaynak: build123d-mcp README ("Claude Code"; orada sunucu adı `build123d-mcp`, bu hub'da `build123d`), bu makinede
Claude Code ile denenmedi; aynı komut stdio üzerinden elle başlatılıp `initialize` ve `tools/list` ile denendi.
Düzenledikten sonra Claude Code'u yeniden başlat.

Codex, proje kökünde `.codex/config.toml`:

```toml
[mcp_servers.build123d]
command = "uv"
args = ["tool", "run", "--python", "3.12", "build123d-mcp@latest"]
```

kaynak: build123d-mcp README ("VS Code, Continue, Cline, Codex CLI": aynı komut ve argümanlar) ve bu hub'ın
`tools/sync.py` çıktı biçimi, bu makinede Codex ile denenmedi.

Antigravity, proje kökünde `.agents/mcp_config.json`:

```json
{
  "mcpServers": {
    "build123d": {
      "command": "uv",
      "args": ["tool", "run", "--python", "3.12", "build123d-mcp@latest"]
    }
  }
}
```

kaynak: bu hub'ın `tools/sync.py` çıktı biçimi, bu makinede Antigravity ile denenmedi.

Bağlandı mı: ajana "build123d MCP araçlarını listele" de. Listede `execute`, `measure`, `validate`, `export` görmelisin.

Ajan olmadan sunucunun cevap verdiğini görmek için (hub kökünde):

```
python skills/cad-build123d/scripts/mcp_smoke.py
```

Betik yalnız standart kütüphaneyle sunucuyu stdio üzerinden başlatır, `initialize` ve `tools/list` çağırır,
`execute` ile bloğu ve deliği kurar, `measure` ve `validate` ile ölçüp elle hesapla karşılaştırır. Başka bir
başlatma komutu için `--server "<komut>"` ver. Bu makinede denendi (9 Aralık 2026). Gerçek çıktı (araç listesi
kısaltıldı):

```
server: build123d-mcp 0.3.91, protocol 2025-06-18
tools (48): analyze_printability, bank_candidate, compare, ... validate, version, view_axes, workflow_hints
version: build123d-mcp: 0.3.91, build123d: 0.13.0
volume: measured 11497.345 mm3, expected 11497.345 mm3, diff 0.0000 %
bbox size: [40.0, 30.0, 10.0] mm, faces: 7 (expected 7)
hole: diameter 8.000 mm, axis [0.0, 0.0, 1.0]
validate: Validity gate: PASS, n_solids 1, brep_valid True
PASS
```

Test kaydı: `tests/cad-build123d/block-with-hole-mcp.md`.

### 3. Ajana parça yaptır ve ölçtür (2 dakika)

Ajana şu metni yapıştır:

```text
build123d MCP sunucusunu kullan. reset() çağır. 40 x 30 x 10 mm bir blok yap,
ortasına boydan boya Ø8 mm delik aç, show(part, "part") ile kaydet.
Sonra measure("part") ve validate("part") çalıştır. Hacmi, sınır kutusunu ve
validate sonucunu ölçülen sayılarla yaz; beklenen hacim 11497.35 mm3 ile karşılaştır.
Geçerse out/block_with_hole.step olarak STEP dışa aktar.
```

Beklenen: `measure` içinde `"volume": 11497.3452`, `xsize 40.0`, `ysize 30.0`, `zsize 10.0`, yüzey envanterinde
`"diameter": 8.0` olan bir silindir; `validate` için `Validity gate: PASS`, `"n_solids": 1`. Bu sayılar 8 Aralık 2026'da
bu makinede MCP ile alındı.

### 4. MCP olmadan (1 dakika)

Depo kökünde:

```
python programs/build123d/examples/block_with_hole.py
python skills/cad-build123d/scripts/measure.py out/block_with_hole.step --expect-volume 11497.35 --expect-bbox 40 30 10
```

bu makinede denendi (8 Aralık 2026). Örnek betiğin özü 10 satır:

```python
import math
from build123d import Box, Cylinder, export_step

L, W, H, HOLE_D = 40.0, 30.0, 10.0, 8.0
part = Box(L, W, H) - Cylinder(HOLE_D / 2, H)   # ikisi de merkezde, delik boydan boya
expected = L * W * H - math.pi * (HOLE_D / 2) ** 2 * H
bb = part.bounding_box()
print(round(part.volume, 4), round(expected, 4), bb.size, part.is_valid)
export_step(part, "block_with_hole.step")
```

Beklenen çıktı (bu makinede): `hacim : 11497.3452 mm3 (beklenen 11497.3452)`, `kutu : 40.000 x 30.000 x 10.000 mm`,
`geçerli : True`. `measure.py` son satırda `"pass": true` basar ve çıkış kodu 0 olur.

## Beklenen ölçümler

| Ölçü | Beklenen | Bu makinede (8 Aralık 2026) |
|---|---|---|
| Hacim | 11497.3452 mm3 | 11497.3452 mm3 |
| Sınır kutusu | 40 x 30 x 10 mm | 40.0 x 30.0 x 10.0 mm (X -20..20, Y -15..15, Z -5..5) |
| Katı sayısı | 1 | 1 |
| Geçerlilik | True / PASS | `is_valid` True, `validate` PASS |
| Yüzey alanı | yalnız bilgi | 3950.7964 mm2 |

## Başarısızlık nasıl görünür, ne yapılır

| Görünen | Anlamı | Çözüm |
|---|---|---|
| Hacim 11748.67 mm3 | delik silindiri kısa (yükseklik 5), merkezde durduğu için boydan boya geçmedi (bu makinede denendi) | silindir yüksekliği en az blok kalınlığı kadar olsun, ya da `BuildPart` içinde `Hole(4)` kullan |
| Hacim 12000 mm3, yüz sayısı 6 | delik hiç açılmadı (çıkarma ıskaladı) | silindirin konumunu kontrol et, `measure` ile yüz sayısına bak |
| `measure.py` çıkış kodu 1, `"pass": false` | bir kontrol tutmadı | `checks` listesinde hangisinin `false` olduğuna bak |
| `UnicodeEncodeError: 'charmap'` | Windows konsolu Türkçe harf basamadı | betikte `sys.stdout.reconfigure(encoding="utf-8")` (hub betiklerinde var) ya da ortam değişkeni `PYTHONUTF8=1` (cmd: `set PYTHONUTF8=1`, PowerShell: `$env:PYTHONUTF8=1`) |
| Ajan araçları görmüyor | sync çalışmadı ya da ajan yeniden başlatılmadı | `python tools/sync.py`, sonra ajanı kapatıp aç; adım 1'deki `--version` komutunun çalıştığını gör |
| Sunucu başlarken zaman aşımı | ilk indirme sürüyor | adım 1'i bir kez çalıştır, ajanı yeniden başlat |

## Sonuç kaydı

Testi yapan şu satırı doldurur (yayın notuna ya da PR açıklamasına):

```
tarih | işletim sistemi | ajan aracı | build123d-mcp sürümü | ölçülen hacim | validate | sonuç
2026-12-08 | Windows 11 | elle stdio istemcisi + düz Python | 0.3.91 | 11497.3452 | PASS | geçti
2026-12-09 | Windows 11 Pro (sıfır kurulum: uv 0.13.13, build123d 0.14.0) | düz Python (`uv run --with build123d`) + measure.py | 0.3.91 | 11497.3452 | is_valid True | geçti
2026-12-09 | Windows 11 Pro, Python 3.12 | `mcp_smoke.py` (ajansız stdio istemcisi) | 0.3.91 (build123d 0.13.0) | 11497.3452 | PASS | geçti
```
