# cad-fusion360 · yanıt biçimi, hatalar, zaman aşımı

> Kaynak: fusion360-mcp-server `AGENTS.md` "Response shape", README "Notes",
> `src/fusion360_mcp/connection.py`, `src/fusion360_mcp/server.py`, `addon/server/hints.py`,
> `addon/server/event_bridge.py` (commit `19b9f1e`). Lisans MIT. Bu makinede denenmedi.

## Başarılı yanıt

`AGENTS.md`'ye göre her araç sözlük biçiminde döner. Değiştiren araçlarda `deltas` da gelir:

```json
{
  "ok": true,
  "body_name": "Body1",
  "deltas": {
    "body_count_before": 0, "body_count_after": 1, "body_count_delta": 1,
    "mass_g_before": 0.0, "mass_g_after": 7.85, "mass_g_delta": 7.85,
    "bbox_before": null, "bbox_after": {"min": [0,0,0], "max": [1,1,1]}
  }
}
```

İstemci bunu metin olarak gösterir: ilk satır `**<araç>** OK`, sonra `anahtar: değer` satırları, sonra
`deltas` (kaynak: `server.py` `_format_result`).

`deltas` nasıl okunur (`AGENTS.md`):

- `boolean_operation` sonrası `body_count_delta: 0, mass_g_delta: 0` ise işlem bir şey yapmamıştır;
  tekrar etmeden önce `check_interference`.
- Kütlenin üç basamak kayması büyük olasılıkla yanlış birimdir (mm yerine cm).

## Hatalı yanıt

Hata istisna olarak değil veri olarak döner, istemci sonucu `isError=True` işaretler:

```json
{
  "ok": false,
  "error_kind": "PROFILE_NOT_CLOSED",
  "error_message": "No profiles in sketch",
  "hints": ["close the loop", "..."],
  "traceback": "..."
}
```

Bilinen `error_kind` değerleri (`AGENTS.md`), ne yapılır (`hints.py` ipuçlarından özet):

| `error_kind` | Ne demek | İlk adım |
|---|---|---|
| `NO_ACTIVE_DESIGN` | açık tasarım yok | Fusion'da bir tasarım aç |
| `PROFILE_NOT_CLOSED` | eskizde kapalı profil yok | uçları birleştir, `get_scene_info` ile `profile_count` oku |
| `SKETCH_NOT_FOUND` | eskiz adı yok | `get_scene_info` ile eskizleri listele |
| `BODY_NOT_FOUND` | gövde adı yok | `get_scene_info` ya da `list_components` |
| `SELF_INTERSECTION` | geometri kendini kesiyor | özelliği küçült ya da böl |
| `REGEN_FAILED` | özellik yeniden üretilemedi | zaman çizelgesinde silinmiş referans ara |
| `BOOLEAN_NO_OP` | boolean değişiklik yapmadı | `check_interference`, gerekirse `move_body` |
| `INVALID_INPUT` | parametre reddedildi | birimi (cm), enum değerini, varlığın varlığını kontrol et |
| `DESIGN_TYPE_MISMATCH` | işlem bu tasarım tipinde yapılamaz | `get_design_type` |
| `TIMEOUT` | 30 s aşıldı | tekrar etme, önce `get_scene_info` |
| `UNKNOWN_COMMAND` | eklenti bu komutu bilmiyor | eklenti ile sunucu sürümleri uyuşmuyor olabilir |
| `UNKNOWN` | sınıflanamadı | `traceback`'i oku |

## Zaman aşımı ve tekrar

- Eklentinin ana iş parçacığı köprüsü 30 s sonra komutu **iptal eder**; istemci 45 s bekler ki yapılandırılmış
  `TIMEOUT` yanıtını alsın (README "Notes", `connection.py` `_TIMEOUT = 45.0`).
- `ping` 5 s ile ve tekrar olmadan gönderilir (`connection.py` `_PING_TIMEOUT`).
- Yalnız okuyan komutlar bağlantı koparsa 2 kez yeniden denenir; **değiştiren komutlar hiç tekrar edilmez**,
  çünkü eklenti komutu zaten uygulamış olabilir (`connection.py` `send_command`).
- Kural: TIMEOUT ya da bağlantı hatasından sonra `get_scene_info` çağır, değişiklik uygulanmış mı bak,
  sonra karar ver.

## Bağlantı hatası

Eklentiye ulaşılamıyorsa:

```
Not connected to Fusion 360.  Make sure the add-in is running.
```

ya da sunucu katmanında "Make sure Fusion 360 is running and the Fusion360MCP add-in is started."
(kaynak: `connection.py`, `server.py`). Çözüm: Fusion'ı aç, Shift+S → Add-Ins → Fusion360MCP → Run.

## Kablo protokolü (tanı için)

Sunucu eklentiye satır sonuyla biten JSON gönderir: `{"type": "<komut>", "params": {...}}` ve bir JSON
yanıt satırı bekler; yanıt `{"status": "success", "result": {...}}` ya da `{"status": "error", "message": ...}`
biçimindedir (kaynak: `connection.py`, `event_bridge.py`). `ping` için eklenti
`{"ok": true, "status": "pong"}` sonucunu Fusion API'ye gitmeden döner (`event_bridge.py`).
`skills/cad-fusion360/scripts/check_addin.py` bu protokolle yalnız `ping` gönderir.
