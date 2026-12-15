# SolidCraft · bilinen tuzaklar

> Durum: draft. "denendi" yazanlar bu makinede SolidCraft 0.53.0 ile görüldü (8 Aralık 2026); diğerleri kaynaktan.

Amaç: SolidCraft ile yaşanan ve tekrar edilmemesi gereken hataları kaydetmek.

## Kurulum

- **T1 · Sürüm farkı.** Bu makinede 0.53.0 denendi, kaynakta en yeni 0.58.2. 0.53'te `solidcraft-cli skill`
  alt komutu yok (denendi: kullanım metni basıp çıkıyor); kaynak belgeler onu anlatıyor. Skill'leri her sürümde
  MCP aracı `skill_reference` ile oku.
- **T2 · PATH.** Eski Windows kurulumları `solidcraft-cli` klasörünü PATH'e eklemez (kaynak: README). Tam yol ver.
- **T3 · İki aynı adlı sunucu.** SolidCraft uygulaması açıldığında Claude Code, Codex, Claude Desktop gibi
  istemcilerin kullanıcı ayarına kendisi `solidcraft` sunucusu ekler (kaynak: `docs/mcp.md`; bu makinede
  `mcp setup --dry-run` girdilerin var olduğunu gösterdi). Hub'ın `.mcp.json` girdisi de aynı adı taşır. Hangisinin
  kazandığı ajan aracına bağlı: bilinmiyor: yayında bakılacak. Komut ikisinde de aynıysa sorun çıkmaz.
- **T4 · Yayında gizlilik.** `solidcraft-cli mcp setup --dry-run` yazacağı istemci ayar dosyalarını içerikleriyle
  ekrana basar (denendi): kullanıcı adı, klasörler, başka ayarlar görünür. Canlı yayında ekrana yansıtma.

## Modelleme

- **T5 · "ok" kanıt değildir.** Iskalayan bir kesim başarı döndürür, hacim değişmez (kaynak: modeling skill).
  Her aşamadan sonra `measure`.
- **T6 · Delik noktası yüzde olmalı.** `solid.hole {"position":[0,0,12]}` 10 mm'lik blokta reddedilir:
  `` `position` [0, 0, 12] is not on a face of a body; pick a point on the face to drill `` (denendi).
  Derinlik, girdiği yüzden ölçülür, `position`'dan değil (kaynak: `solidcraft-cli commands --id solid.hole`).
- **T7 · batch ya hep ya hiç.** Bir adım hata verirse `"ok": false`, `"rolled_back": true` ve `failed.index` gelir;
  önceki adımlar da geri alınır (denendi: kutu da kayboldu). Yalnız o adımı düzelt, batch'i yeniden gönder.
  `failing` var ama `failed` yoksa adımlar kaldı, bir özellik bozuk: yeniden gönderme, `timeline.edit` ile düzelt.
- **T8 · Betikte `--param` ve koordinatlı seçimler.** `solidcraft-cli eval plate-counterbore.json --param L=120`
  betiği yeni değerle baştan oynatır, kenar seçimi `[40,25,3]` artık kenarda olmaz ve adım düşer:
  `step 9 (solid.fillet): ... [40, 25, 3] is where 2 edges meet: give a point along one edge` (denendi).
  Kayıtlı `.sc` üzerinde aynı değişiklik çalışır (denendi: 35335.2 mm³). İfadeyle verilen konumlar
  (`[0,0,"T"]`) betikte de izler (denendi).
- **T9 · Kenar seçimi en yakın kenara oturur.** Kenardan gövde boyunun %5'inden uzak nokta reddedilir; büyük
  gövdede bu pay geniştir, yanlış kenara oturabilir. Kenar ortasını hesapla (kaynak: modeling skill).
- **T10 · XZ eskizinde y = -z** (kaynak: modeling reference). Ön duvardaki pencere ters yükseklikte çıkar.
- **T11 · Kavis önce, kabuk sonra.** İstisna: kabuğun kaldırdığı yüzün kenarı kabuktan sonra yuvarlanır
  (kaynak: modeling skill).
- **T12 · Paylaşılan oturum.** Paralel çalışan alt ajanlar aynı MCP tasarımını paylaşır; paralel iş
  `solidcraft-cli` ile yapılır (kaynak: checking skill).
- **T13 · Boolean retry uyarısı.** `Boolean retry: ...` uyarısında hacim tutmuyorsa geometri yanlış olabilir
  (kaynak: modeling reference).

## Ölçüm

- **T14 · Silindir `origin` delik başlangıcı değildir.** `body_topology` 10 mm'lik bloktaki delik için
  `origin: [0, 0, -92.98]`, `extent: [92.98, 102.98]` verdi (denendi). x ve y deliğin konumudur; Z aralığı
  `origin_z + extent` = 0 ile 10 mm. `origin`'in Z değerini delik başı diye okuma.
- **T15 · Kütle varsayılan malzemeyle.** Malzeme atanmamışsa `mass_g` 1.29 g/cm³ ile hesaplanır (denendi).
- **T16 · Simetrik parçada ağırlık merkezi konum söylemez.** Delik ve pim konumları `body_topology` ile okunur
  (kaynak: modeling skill).
- **T17 · Yüz sayısı.** Mantıksal `faces` ile karşılaştır, `kernel.faces` ile değil (kaynak: modeling reference).

## Dışa aktarma

- **T18 · İzinli klasörler.** MCP sunucusu yalnız tasarımın klasörüne, `--allow-path` klasörlerine ve kendi geçici
  klasörüne yazar; gizli klasörler (`.git`, `AppData`) dışarıda (kaynak: `docs/mcp.md`). Bu makinede denendi
  (15 Aralık 2026, SolidCraft 0.59.0, uygulama kapalıyken headless sunucu): `file.save_as` depodaki `out/` altına
  yazmayı `outside the folders this agent may use ... allow another folder with --allow-path DIR` hatasıyla
  reddetti; izinli klasörler `%LOCALAPPDATA%\SolidCraft\recovery` ve sunucunun geçici klasörüydü. Çözüm: dosyayı
  geçici klasöre kaydedip kopyala, ya da sunucuyu `--allow-path <iş klasörü>` ile başlat.
- **T19 · `run` hata verirse hiçbir şey yazılmaz** (kaynak: `solidcraft-cli --help`). Bozuk bir STEP kalmaz,
  ama eski bir STEP klasörde durabilir: tarihine bak.

## Tuzak kaydı biçimi

Yeni tuzak bir satır olarak eklenir:

```
- **T<n> · <kısa ad>.** <ne oldu, gerçek hata metni>. <ne yapılır>. (denendi: <tarih, sürüm> | kaynak: <dosya>)
```
