# Fusion 360 · bilinen tuzaklar

> Durum: taslak. Aşağıdaki tuzaklar kaynakta yazılı olanlardır (commit `19b9f1e`); bu makinede yaşanmadı.
> Yayında yaşanan her yeni tuzak en alttaki biçimle eklenir.

Amaç: Fusion 360 ile yaşanan ve tekrar edilmemesi gereken hataları kaydetmek.

## Kurulum

| Tuzak | Belirti | Önlem | Kaynak |
|---|---|---|---|
| Eklenti Fusion açılınca kendiliğinden başlamaz | "Not connected" | Her Fusion oturumunda Shift+S → Add-Ins → Fusion360MCP → Run | `addon/Fusion360MCP.manifest` (`"runOnStartup": false`), `AGENTS.md` |
| Eklenti klasörü yanlış yerde | Add-Ins listesinde Fusion360MCP yok | `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\Fusion360MCP` | README |
| 9876 portu dolu | `[MCP] Bind failed` | portu boşalt ya da iki tarafta aynı `FUSION_MCP_PORT` | `socket_server.py`, `connection.py` |
| Socket'te kimlik doğrulama yok | herkes komut gönderebilir | yalnız `localhost`; `FUSION_MCP_HOST=0.0.0.0` yapma | README "Security note", `Fusion360MCP.py` |
| Fusion'da açık diyalog | komutlar zaman aşımına uğrar | diyaloğu kapat | `AGENTS.md` Troubleshooting |

## Modelleme

| Tuzak | Belirti | Önlem | Kaynak |
|---|---|---|---|
| mm ile cm karıştırmak | parça 10 kat büyük ya da küçük; kütle binlerce kat sapar | her sayıyı cm'ye çevir, `deltas` ile kontrol et | README, `AGENTS.md` ("shifts mass by three orders of magnitude") |
| Bir çağrıda birden çok işlem | eklenti çöker | her çağrıda tek işlem | README "Notes", `AGENTS.md` |
| `execute_code` içinde döngü, uzun kod | eklenti çöker | döngü yok, ~15 satırın altı, önce özel araç | `AGENTS.md` |
| Zaman aşımından sonra komutu tekrar etmek | işlem iki kez uygulanır | değiştiren komutlar otomatik tekrar edilmez; önce `get_scene_info` | README "Notes", `connection.py` |
| Hata yoksa işlem oldu sanmak | sessiz başarısızlık | her adımdan sonra `get_scene_info` / `get_object_info` | `AGENTS.md` "Verify after each step" |
| Boolean hiçbir şey yapmadı | `body_count_delta: 0, mass_g_delta: 0` | tekrar etmeden önce `check_interference` | `AGENTS.md` |
| `undo` tasarımı direct moda geçirir | parametrik geçmiş kaybolur | `undo` aracının koruması var; yine de sonra `get_design_type` | README |
| Kazara direct mod | geçmişli özellikler çalışmaz | `set_design_type parametric` | README "Design Type Safety" |
| Açık profil | `PROFILE_NOT_CLOSED` | çizgilerin uçları ortak olsun, `add_constraint` coincident | `hints.py` |
| Bir eskizde birden çok kapalı bölge | `extrude` yanlış bölgeyi alır (`profile_index` varsayılan 0) | ilk parçada her eskize tek kapalı şekil; delik için `create_hole` | `tools.py`, `command_handler.py` |
| `delete_all` | bütün zaman çizelgesi silinir | yalnız kullanıcı açıkça isterse | README, `tools.py` |
| (2026+) araçları eski Fusion'da | araç hata verir | Fusion'ı güncelle ya da başka araç | README |

Açık: `extrude` `direction=negative` davranışı. Eklenti `direction == "negative"` değerini
`setDistanceExtent` çağrısının ilk argümanı olarak geçiriyor (`command_handler.py`). Autodesk belgesinde bu
argümanın anlamı (simetrik mi, yön mü) bu makineden okunamadı (sayfa 404). Yayında `negative` ile bir extrude
yapılıp bbox'a bakılacak; o zamana kadar `positive` ya da `symmetric` kullan.

## Ölçüm

| Tuzak | Önlem | Kaynak |
|---|---|---|
| `get_bounding_box` cm döner | rapora mm'ye çevirerek yaz | `tools.py` |
| `render_view` büyük (~200 KB ile 2 MB base64) | yalnız mantıklı kontrol noktalarında | `AGENTS.md` |
| Hacim biriminin cm³ olduğu | ilk duman testinde teyit et | Açık, [smoke-test.md](smoke-test.md) |

## Dışa aktarma

| Tuzak | Önlem | Kaynak |
|---|---|---|
| `file_path` verilmezse dosya Masaüstü'ne gider | yolu açıkça ver | `command_handler.py` |
| CAM post işlemcisi bulut sürümünde yerel gelmez | `cam_post_process`'e tam `.cps` yolu ver | README |

## Tuzak kaydı biçimi

```
### <kısa ad>
- Tarih, kim, Fusion sürümü:
- Belirti (aracın tam yanıtı):
- Neden:
- Çözüm:
- Kaynak / kanıt:
```
