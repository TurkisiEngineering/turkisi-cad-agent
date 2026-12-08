# FreeCAD · bilinen tuzaklar

> Durum: taslak (draft). Buradaki tuzaklar kaynak belgelerden alındı; hiçbiri bu makinede yaşanmadı.
> Yayında yaşanan her tuzak aşağıdaki biçimle eklenir.

Amaç: FreeCAD ile yaşanan ve tekrar edilmemesi gereken hataları kaydetmek.

## Kurulum

| Tuzak | Ne olur | Ne yap | Kaynak |
|---|---|---|---|
| Bütün repoyu `Mod` içine kopyalamak | tezgâh görünmez | yalnız `addon\FreeCADMCP`; `Mod\FreeCADMCP\InitGui.py` olmalı | `docs/installation.md` |
| `freecad-mcp` paketini FreeCAD'in Python'una kurmak | iki ortam karışır | MCP sunucusu uv ile, ayrı Python 3.12+ ile çalışır | `docs/installation.md` |
| 1.1 klasör tablosunu 26.3'e körü körüne uygulamak | eklenti yanlış yerde kalır | yolu `FreeCAD.getUserAppDataDir()` ile sor | `docs/installation.md`, FreeCAD 26.3 sürüm notu |
| RPC sunucusunu başlatmayı unutmak | araçlar bağlanamaz | her açılışta **Start RPC Server** ya da **Auto-Start Server** | `docs/installation.md`, `docs/configuration.md` |
| Eklentiyi güncelleyip paketi güncellememek (ya da tersi) | araç cevabı sürüm uyarısıyla başlar | uyarının dediği tarafı güncelle, FreeCAD'i yeniden başlat | `docs/installation.md` |
| HTTP/SSE istemcisini 9875'e bağlamak | çalışmaz | 9875 XML-RPC portu; MCP stdio ile başlar | `docs/installation.md` |

## Modelleme

| Tuzak | Ne olur | Ne yap | Kaynak |
|---|---|---|---|
| Draft nesnesinde istenen adı kullanmaya devam etmek | sonraki çağrı nesneyi bulamaz | dönen `object_name` değerini kullan | `server.py`, `create_object` |
| Python tabanlı bir türü `create_object` ile kurmaya çalışmak | tür bulunamaz | `Part::Tube` ve dört Draft fabrikası dışındakiler `execute_code` ile | `server.py`, `create_object` |
| Bir betik hatası sonrası belgenin temiz olduğunu sanmak | hatadan önceki değişiklikler kalır | `execute_code(..., rollback=True)` kullan ya da `get_objects` ile bak | `docs/execution.md` |
| `rollback=True` ile her şeyin geri alındığını sanmak | değişkenler, yazılan dosyalar, görünüm geri gelmez | sonucu `get_objects` ile oku | `docs/execution.md` |
| İki betiği üst üste göndermek | `SCRIPT_BUSY`, `mutation_outcome: not_started` | ilki bitince yeniden dene | `docs/execution.md` |
| Uzun işi `execute_code` ile 90 s'de bitirmeyi beklemek | zaman aşımı, ama görev **çalışmaya devam eder** (`still_running`) | `get_task_status(task_id)` ile bekle, tekrar gönderme; uzun işe `timeout` ver | `docs/execution.md` |
| Ağır OCCT işini (helis, loft, çok B-spline boolean) GUI'de koşmak | FreeCAD donabilir ya da çökebilir | `execute_code_headless` (ayrı `freecadcmd` süreci) | `docs/execution.md` |
| `GUI_DISPATCH_STUCK` sonrası devam etmek | sonraki GUI işleri reddedilir | `get_rpc_status` ile bak; düzelmezse FreeCAD'i yeniden başlat | `docs/execution.md` |
| `execute_code` hatası sonrası `Proxy`'si kurulmamış `FeaturePython` nesnesine dokunmak (geliştirme sürümü) | GUI iş parçacığı kilitlenebilir | önce incele, sonra değiştir | `docs/execution.md` |
| FEM'de birimsiz kuvvet | `execute_code` içinde `Force = 1000` 1 N demektir | `"1000 N"` yaz, dönen `applied_loads` değerini oku | `docs/tools.md` |

## Ölçüm

| Tuzak | Ne olur | Ne yap | Kaynak |
|---|---|---|---|
| "Betik başarılı" ile "geometri doğru" sanmak | yanlış parça "tamam" diye raporlanır | `completed` geometriyi onaylamaz; hacim, sınır kutusu, `isValid()` ölç | `docs/execution.md` |
| Ekran görüntüsünü ölçüm sanmak | göz yanılır | sayı yalnız `Shape` özelliklerinden gelir; bkz. [verify.md](verify.md) | hub kuralı (`AGENTS.md` kural 3) |
| Ekran görüntüsünün başka belgeyi göstermesini beklemek | görüntü gelmez | isteğe bağlı görüntü yalnız gösterilen belge içindir; `get_view` kullan | `docs/tools.md` |

## Dışa aktarma

| Tuzak | Ne olur | Ne yap | Kaynak |
|---|---|---|---|
| Büyük STEP'i varsayılan zaman aşımıyla dışa aktarmak | zaman aşımı, iş sürer | `execute_code` `timeout` parametresi (en çok 1800 s) | `docs/execution.md` |
| `Ctrl+A` ile her şeyi seçip dışa aktarmak | görünmez nesneler de gider | yalnız istenen nesneyi seç | [Std Export](https://wiki.freecad.org/Std_Export) |
| Headless betikte yolu MCP makinesine göre değil FreeCAD makinesine göre yazmak | dosya bulunamaz | headless betik MCP sunucusunun makinesinde koşar | `docs/execution.md` |

## Tuzak kaydı biçimi

Yeni tuzak bir tablo satırı olarak eklenir: **Tuzak · Ne olur · Ne yap · Kaynak**. Kaynak bir belge yolu,
URL ya da "yayında yaşandı, <tarih>" olur. Kaynağı olmayan tuzak eklenmez.
