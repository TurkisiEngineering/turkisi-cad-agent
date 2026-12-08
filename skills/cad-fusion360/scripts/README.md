# cad-fusion360 · scripts

> Durum: taslak. İki betik de yalnız Python standart kütüphanesini kullanır, hiçbir şey kurmaz ya da değiştirmez.
> Bu makinede Fusion olmadan denendi: `check_addin.py` kapalı portta FAIL, sahte bir pong sunucusuna karşı OK verdi.
> Gerçek Fusion360MCP eklentisine karşı denenmedi.

Amaç: Bu skill'in çalıştırdığı yardımcı betikleri tutmak.

## Betik listesi

| Betik | Ne yapar | Kaynak |
|---|---|---|
| `check_addin.py` | eklentinin TCP portuna (varsayılan `localhost:9876`) bağlanır, `{"type": "ping", "params": {}}` gönderir, `pong` bekler | protokol: fusion360-mcp-server `src/fusion360_mcp/connection.py`, `addon/server/event_bridge.py` |
| `expected_block.py` | boydan boya delikli bloğun beklenen bbox ve hacmini mm ve cm olarak yazar | elle hesap |

## Nasıl çalıştırılır

Depo kökünden:

```
python skills/cad-fusion360/scripts/check_addin.py
python skills/cad-fusion360/scripts/check_addin.py --port 9876 --timeout 5
python skills/cad-fusion360/scripts/expected_block.py 40 30 10 8
```

`check_addin.py` çıkış kodu 0 ise eklenti cevap verdi; MCP katmanı ayrı bir konudur, onu ajandan `ping` ile dene.
`FUSION_MCP_HOST` ve `FUSION_MCP_PORT` ortam değişkenleri sunucudaki gibi varsayılanı değiştirir.
