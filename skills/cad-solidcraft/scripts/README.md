# cad-solidcraft · scripts

> Durum: draft.

Amaç: Bu skill'in çalıştırdığı yardımcı betikleri tutmak (yalnız standart kütüphane ya da programın kendi ortamı).

## Betik listesi

| Betik | Ne yapar |
|---|---|
| `mcp_smoke.py` | `solidcraft-cli mcp --headless` başlatır, MCP el sıkışması yapar, araçları listeler, 40 x 30 x 10 mm Ø8 delikli bloğu bir `batch` ile kurar, `measure` ve `body_topology` ile hacmi (beklenen 11497.3 mm³), kutuyu ve deliği kontrol eder. Dosya yazmaz, ayar değiştirmez. |

## Nasıl çalıştırılır

Hub kökünde (bu makinede denendi, 8 Aralık 2026, SolidCraft 0.53.0, Python 3.13):

```powershell
python skills/cad-solidcraft/scripts/mcp_smoke.py
python skills/cad-solidcraft/scripts/mcp_smoke.py --cli "C:\Program Files\SolidCraft\solidcraft-cli.exe"
```

Çıkış kodu 0 ve son satır `PASS`: sunucu çalışıyor ve ölçüm tutuyor. 1 ve `FAIL: ...`: neden aynı satırda.
