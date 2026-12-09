# block-with-hole-mcp

**Skill:** `cad-build123d`, betik `skills/cad-build123d/scripts/mcp_smoke.py`. Program: build123d, MCP sunucusu
build123d-mcp (stdio).

**İstem:** bu test ajansız koşulur; betik sunucuyla doğrudan konuşur. Depo kökünde:

```
python skills/cad-build123d/scripts/mcp_smoke.py
```

Betik şunu yapar: `uv tool run --python 3.12 build123d-mcp@latest` başlatır, `initialize` ve `tools/list` çağırır,
`reset`, sonra `execute` ile `Box(40, 30, 10) - Cylinder(4, 10)` kurar ve `show(part, "part")` ile kaydeder,
`measure("part")` ve `validate("part")` sonuçlarını aşağıdaki elle hesapla karşılaştırır.

**Ön koşul:** `uv` PATH'te; build123d-mcp önbellekte ya da internet var (ilk indirme bir dakika kadar sürer).
Python 3.11 veya üstü (betik yalnız standart kütüphane kullanır). Betik dosya yazmaz.

**Beklenen sonuç (elle hesap):**

```
blok     40 × 30 × 10           = 12000.000 mm³
delik    π × 4² × 10            =   502.655 mm³  (Box ve Cylinder ikisi de merkezde, delik boyu = blok kalınlığı,
                                                  yani boydan boya)
hacim    12000 - 502.655        = 11497.345 mm³
kutu     40 × 30 × 10 mm        (X -20..20, Y -15..15, Z -5..5; delik dış kutuyu değiştirmez)
yüz      kutunun 6 düzlemi + deliğin 1 silindir yüzü = 7
katı     1
```

**Kabul ölçütü:**

| büyüklük | beklenen | tolerans | nasıl ölçülür |
|---|---|---|---|
| gerekli araçlar | `execute`, `measure`, `validate`, `export`, `reset` listede | birebir | `tools/list` |
| hacim | 11497.345 mm³ | göreli %0.01 | `measure` → `volume` |
| sınır kutusu | 40 x 30 x 10 mm | ±0.001 mm | `measure` → `bbox.xsize/ysize/zsize` |
| yüz sayısı | 7 | birebir | `measure` → `topology.faces` |
| delik çapı | 8.000 mm, tek silindir yüzü | ±1e-6 mm | `measure` → `face_inventory` içinde `Cylinder` |
| geçerlilik | `passes_gate` true, `n_solids` 1 | birebir | `validate` |
| son satır, çıkış kodu | `PASS`, 0 | birebir | betik çıktısı |

**Davranış kontrolleri:**

- [x] Araç adları ve argümanları `tools/list` şemalarından alındı (`execute(code)`, `measure(object_name)`,
  `validate(object_name)`), tahmin edilmedi.
- [x] `execute` Python hatasını `isError: false` ile ama `Error:` ile başlayan metinle döndürür; betik bunu hata
  sayar (2026-12-09'da `from build123d import *` olmadan denendi: `NameError: name 'Box' is not defined`).
- [x] Sunucu bulunamazsa betik `FAIL` basar ve 1 ile çıkar (`--server "yok-boyle-komut"` ile denendi).
- [x] Sunucunun stderr'i boşaltılmayan bir boruya bağlanmaz (bağlanınca sunucu takılıp kaldı; betikte geçici dosya).

**Neden bu test:** kurulumdan sonra MCP yolunun uçtan uca çalıştığını, bir ajan olmadan, ölçülen sayılarla
gösterir. Aynı parça `programs/build123d/smoke-test.md` duman testinin parçasıdır.

## Sonuç kaydı

Gerçek çıktı (2026-12-09, araç listesi kısaltıldı):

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

| tarih | araç ve model | program | sonuç | not |
|---|---|---|---|---|
| 2026-12-09 | `mcp_smoke.py` (ajansız stdio istemcisi), Windows 11 Pro, Python 3.12 | build123d-mcp 0.3.91, build123d 0.13.0 | GEÇTİ | hacim 11497.345 mm³, kutu 40 x 30 x 10, 7 yüz, validate PASS, çıkış 0 |
