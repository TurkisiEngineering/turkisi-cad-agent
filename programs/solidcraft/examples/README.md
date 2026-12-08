# SolidCraft · örnekler

> Durum: draft. İki örnek de bu makinede SolidCraft 0.53.0 ile çalıştırılıp ölçüldü (8 Aralık 2026).

Amaç: SolidCraft için doğrulanmış örnek parçaları listelemek.

## Örnek listesi

| Dosya | Parça | Beklenen (elle) | Ölçülen | Yüz |
|---|---|---|---|---|
| [block-with-hole.json](block-with-hole.json) | 40 x 30 x 10 mm blok, Ø8 boydan boya delik, parametreler L, W, T, D | 12000 - 160π = 11497.3 mm³ | 11497.3 mm³ | 7 |
| [plate-counterbore.json](plate-counterbore.json) | 80 x 50 x 6 mm plaka, R5 köşeler, 4 havşalı delik (Ø3.4, Ø6.5 x 3.3) | 23335.2 mm³ (kaynak) | 23335.2 mm³ | 22 |

![block-with-hole, izometrik](block-with-hole.png)

`plate-counterbore.json`, SolidCraft'ın `skills/solidcraft-modeling/reference.md` dosyasındaki çalışılmış örneğin
birebir kopyasıdır (lisans MIT ya da Apache-2.0, kaynak: <https://github.com/tangency-labs/solidcraft>).
Elle kontrol: 80·50·6 = 24000; köşeler 4·5²·(1 - π/4)·6 = 128.8; delikler 4·(π·1.7²·2.7 + π·3.25²·3.3) = 536.1;
toplam 23335.2 mm³.

## Nasıl çalıştırılır

Hub kökünde (bu makinede denendi, 8 Aralık 2026):

```powershell
solidcraft-cli eval programs/solidcraft/examples/block-with-hole.json
solidcraft-cli run programs/solidcraft/examples/block-with-hole.json --out block.step --save block.sc
solidcraft-cli eval block.sc --param D=10
solidcraft-cli snapshot programs/solidcraft/examples/block-with-hole.json --out block.png --view iso --width 480 --height 300
```

Ölçülen: `eval` 11497.345175 mm³, 7 yüz; `D=10` ile 11214.601837 mm³ (12000 - 250π). `run` çıktılarını depoya
değil iş klasörüne yaz (`out/<parca-adi>/`).

Aynı komut listesi MCP'de tek bir `batch` çağrısıdır: `{"commands":[...], "verbose": false}`.

## Her örnekte olanlar

- `<ad>.json`: komut betiği (`{"commands":[...]}`), hem `solidcraft-cli` hem MCP `batch` için.
- Bu README'de: elle hesaplanan beklenen hacim, ölçülen hacim, yüz sayısı, SolidCraft sürümü ve tarih.
- İsteğe bağlı `<ad>.png`: `solidcraft-cli snapshot` görüntüsü.
- Örnek ölçülmeden listeye girmez.
