# Fusion 360 · örnekler

> Durum: taslak. Henüz Fusion'da doğrulanmış örnek yok.

Amaç: Fusion 360 için doğrulanmış örnek parçaları listelemek.

## Örnek listesi

| Örnek | Ne gösterir | Durum |
|---|---|---|
| Blok 40 x 30 x 10 mm, Ø8 boydan boya delik | eskiz, extrude, `create_hole`, bbox ve hacim ölçümü | aday: adımlar ve beklenen değerler [../smoke-test.md](../smoke-test.md) adım 5'te, denenmedi |

Kaynak repoda MCP istemlerine hazır iş akışı şablonları var: `create-box`, `model-threaded-bolt`,
`sheet-metal-enclosure` (kaynak: fusion360-mcp-server README "Prompts"). Açık: bunlar yayında denenip
buraya örnek olarak eklenebilir.

## Her örnekte olanlar

Bir örnek ancak Fusion'da çalıştırılıp ölçüldükten sonra "doğrulandı" olur ve şunları içerir:

- şartname (mm ile, beklenen hacim ve bbox hesaplı)
- ajana verilen istem ya da araç çağrıları sırası (cm ile)
- ölçüm tablosu: beklenen, ölçülen, fark ([../verify.md](../verify.md) biçimi)
- tarih, Fusion sürümü, kim çalıştırdı
- varsa dışa aktarılan STEP dosyasının adı
