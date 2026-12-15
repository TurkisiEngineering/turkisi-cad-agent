---
name: cad-solidcraft
description: Hub skill for modelling, editing and measuring parts in SolidCraft through its own MCP server (solidcraft-cli mcp) or its CLI scripts. Routes to the upstream SolidCraft skills, fixes the working loop (numbers first, small batches, measure every stage, fix not rebuild) and the checks. Use when the user mentions SolidCraft or asks to model, edit or measure a part in SolidCraft (SolidCraft ile parça, SolidCraft modeli, SolidCraft'ta ölç).
status: draft
---

# cad-solidcraft

> Durum: draft. Bu makinede SolidCraft 0.53.0 ile denendi (8 Aralık 2026). İnce bir hub skill'idir: komut
> ayrıntısı SolidCraft'ın kendi skill'lerinde, bu dosya yalnız yolu ve kuralları verir.

## Ne zaman kullanılır

- Kullanıcı SolidCraft dedi ya da `.sc` dosyası verdi.
- Yeni parça kurulacak, var olan tasarım değişecek, bir SolidCraft modeli ölçülecek ya da STEP'e çıkacak.
- Başka bir program adı geçiyorsa bu skill'i yükleme (`AGENTS.md`, kural 1).

## Girdi

- Program kartı: `programs/solidcraft/PROGRAM.md` (birim mm, Z yukarı, `route: mcp`).
- MCP tanımı: `programs/solidcraft/mcp.json` (`"status": "active"` ise kullan).
- Şartname: `out/<parca-adi>/DESIGN_SPEC.md` ya da kullanıcının verdiği ölçüler (`design-spec` skill'i).
- Upstream skill'ler: SolidCraft'ın içinde gömülü, `skill_reference` ile okunur (aşağıda).

## Bağlantı

1. MCP araçları (`batch`, `measure`, `inspect_design`, `body_topology`, `find_commands`, `call_command`,
   `skill_reference`, `pending`) görünüyorsa sunucu bağlıdır. Sunucu talimatının sonu modu söyler:
   `Backend: headless ...` ya da uygulamaya bağlı.
2. Görünmüyorsa: `programs/solidcraft/smoke-test.md` adım 2. Ajansız kontrol:
   `python skills/cad-solidcraft/scripts/mcp_smoke.py` son satırda `PASS` yazmalı.
3. MCP hiç yoksa aynı komutlar betikle çalışır: `solidcraft-cli eval betik.json` (ölçer, yazmaz),
   `solidcraft-cli run betik.json --out parca.step --save parca.sc`. Ayrıntı:
   `skills/cad-solidcraft/references/cli-scripts.md`.

## Hangi upstream skill, ne zaman

| İş | Yükle |
|---|---|
| yeni parça (plaka, braket, kutu, flanş) | `solidcraft-modeling` |
| var olan tasarımı değiştirmek, bozulan özelliği onarmak | `solidcraft-editing` (+ modeling reference) |
| parametre aralıkları, STEP karşılaştırma, git'te tasarım, build123d'den taşıma | `solidcraft-checking` |
| montaj, eklem, hareket | `solidcraft-mechanisms` |
| sac metal, açınım, DXF | `solidcraft-sheetmetal` |
| hata raporu (çökme, yanlış sayı) | `solidcraft-reporting` |
| eklenti yazmak | `solidcraft-plugins` (gömülü değil, yalnız repoda) |

Nasıl yüklenir:

- MCP ile (tercih): `skill_reference {"skill":"solidcraft-modeling"}` reference.md'yi verir;
  `{"skill":"solidcraft-modeling","file":"SKILL.md"}` iş akışını verir. Bilinmeyen ad, mevcut skill listesini
  döndürür (bu makinede denendi: checking, editing, mechanisms, modeling, reporting, sheetmetal).
- Dosyadan: `https://github.com/tangency-labs/solidcraft/tree/main/skills/<skill>/SKILL.md`.
- `solidcraft-cli skill ...` 0.53'te yok (denendi); yeni sürümlerde var (kaynak: `docs/mcp.md`).

Ayrıntılı eşleme: `skills/cad-solidcraft/references/upstream-skills.md`.

## Adımlar: çalışma döngüsü

1. **Durumu gör.** `inspect_design {"measure":false,"sketches":false}`. Tasarımda özellik varsa
   `new_design` ya da `open` öncesi kullanıcıya sor: kaydedilmemiş iş gider.
2. **Önce sayılar.** Parametreleri, her özelliğin yerini, kenar ve yüz seçimleri için dünya noktalarını ve
   her aşamadan sonra beklenen hacim, sınır kutusu, yüz sayısını yaz. Parçayı XY'de orijine ortala, tabanı Z=0.
3. **Küçük partilerle kur.** Bir aşama bir `batch`, `verbose: false`:
   (a) parametreler + temel gövde, (b) kavis ve kabuk, (c) delikler, kesimler, desenler.
   Kutu, plaka, silindir, delik için eskiz gerekmez: `solid.box`, `solid.cylinder`, `solid.hole` ifade alanlarıyla.
   Riskli adım (eğri yüzlere boolean, ilk kez denenen komut) kendi batch'inde.
4. **Her aşamadan sonra ölç.** `measure {"summary":true}`; hacim, kutu, yüz sayısı hesabınla tutmalı.
   Delik ve pim konumu: `body_topology {"body":"<ad>","faces":"cylinders"}`.
5. **Düzelt, baştan kurma.** Batch düştüyse yalnız `failed.index` adımını düzelt, tekrar gönder (batch zaten geri
   alındı). Kalmış ama bozuk özellik: `timeline.edit` ya da `parameters.change`; `edit.checkpoint` /
   `edit.restore_checkpoint` geri dönmek için.
6. **Parametre testi.** Bir sürüş parametresini değiştir (`batch` + `coalesce_parameters: true`), ölç, geri al.
7. **Kaydet, dışa aktar.** `save {path}` (`.sc`), `export {path}` (`.step`, `.stl`, `.3mf`) iş klasörüne:
   `out/<parca-adi>/`. Sunucunun yazabildiği klasörler: `programs/solidcraft/conventions.md`.

Komut bilmiyorsan: `find_commands {"query":"hole"}` (ilk eşleşme `solid.hole`, denendi). Komut kataloğunu
filtresiz isteme, 100 KB'tan büyük (kaynak).

## Birimler ve eksenler

- mm; ifadeler birim alır (`"30 mm"`, `"30 deg"`); `measure` mm, mm², mm³ verir.
- Z yukarı. Eskiz düzlemi `XZ`'de eskiz y = **-Z**. Tablo: `programs/solidcraft/conventions.md`.
- Parametreyi izlemesi gereken her konum ifade olur (`[0,0,"T"]`); kenar ve yüz seçimleri düz sayıdır.

## Doğrulama

- "ok: true" tek başına kanıt değildir; yalnız hesapla tutan `measure` sayılır.
- Zorunlu kontroller ve rapor tablosu: `programs/solidcraft/verify.md`; hub kuralı `shared/measure-before-claim.md`,
  tablo biçimi `shared/output-format.md`. Bitirmeden önce `cad-verify` skill'i.
- Kütleyi `mass_g`'den alma: malzeme atanmadıysa 1.29 g/cm³ varsayılanla hesaplanır.

Örnek (bu makinede ölçüldü): 40 x 30 x 10 mm blok + Ø8 delik, beklenen 12000 - 160π = 11497.3 mm³,
ölçülen 11497.3 mm³, 7 yüz. Betik: `programs/solidcraft/examples/block-with-hole.json`.

## Tuzaklar

En sık beşi (hepsi: `programs/solidcraft/known-traps.md`):

1. Delik `position` bir yüzün üstünde olmalı; havadaki nokta reddedilir. Derinlik girdiği yüzden ölçülür.
2. Iskalayan kesim başarı döndürür: hacim değişmediyse kesim olmamıştır.
3. Betiği `--param` ile oynatınca koordinatlı kenar seçimleri kayar; kayıtlı `.sc` üzerinde `--param` kullan.
4. `body_topology` silindir `origin`'i delik başı değildir: x, y konumdur, Z aralığı `origin_z + extent`.
5. Paralel alt ajanlar aynı MCP tasarımını paylaşır; paralel iş `solidcraft-cli` betikleriyle yapılır.

## İlgili bilgi kartları

Dizin: `knowledge/INDEX.md`. Parçaya göre seç (ör. delik ve vida için `fastening-joining`, baskı için
`dfm-additive`).
Kart `stub` ise sayısını kullanma, kullanıcıya söyle. Kart `draft` ise sayıyı satırındaki kaynakla birlikte
kullan; "(tek kaynak)" işaretli satırı kullanıcıya ayrıca bildir.

## Kaynak ve lisans

Yöntem ve komut biçimleri SolidCraft'ın `skills/` klasöründen ve `docs/mcp.md` belgesinden özetlendi
(<https://github.com/tangency-labs/solidcraft>, kod lisansı MIT ya da Apache-2.0; SolidCraft adı ve logosu
`LICENSE-BRAND` altında). Bu hub'ın metni Apache-2.0. Upstream metin kopyalanmadı; ayrıntı için onların skill'ini oku.
