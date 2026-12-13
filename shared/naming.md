# Adlandırma

Depo dosyaları, iş klasörleri, parçalar, özellikler ve parametreler için ortak adlandırma.
Program bir adı kabul etmiyorsa programın `programs/<program>/conventions.md` dosyası geçerlidir.

## Dosya ve klasör adları

Depodaki dosya ve klasör adları İngilizce, küçük harf, kebab-case: `snap-fits.md`, `cad-verify/`.

İstisnalar, bilerek büyük harf:

- Kural dosyaları: `AGENTS.md`, `CLAUDE.md`, `README.md`, `SKILL.md`, `PROGRAM.md`, `CONTRIBUTING.md`.
- İş klasöründeki raporlar: `DESIGN_SPEC.md`, `MODEL_LOG.md`, `VERIFY_R<n>.md`, `REVIEW_R<n>.md`,
  `DFM_REVIEW.md`, `EXCHANGE_R<n>.md`, `DRAWING_CHECK.md`, `VIEWS.md`, tersine mühendislikte `RE_INTAKE.md`,
  `PARAM_TABLE.md`, `DEVIATION_R<n>.md`. Büyük harf, bunların insan için rapor olduğunu gösterir.
  `REQUEST.md`, `WORKFLOW.json` ve `OUTPUT_REVIEW_R<n>.md` işin kapsamını, devirleri ve çıktı kararını tutar.
  Tam liste [output-format.md](output-format.md) içinde.

## Parça adları

- Küçük harf, ASCII, kebab-case: `montaj-braketi`, `pcb-kutusu-alt`.
- Türkçe karakterler ASCII'ye çevrilir: ç→c, ğ→g, ı→i, ö→o, ş→s, ü→u. Boşluk yerine `-`.
- Parça adı iş klasörünün ve bütün dışa aktarılan dosyaların önekidir: `out/montaj-braketi/montaj-braketi-r2.step`.
- Revizyon her zaman `-r<n>` ile biter, tarih dosya adına yazılmaz (tarih rapor başlığındadır).
- Müşteri adı, kişi adı ya da kişisel klasör adı parça adına girmez.

## Özellik adları

Modeldeki her özelliğe (feature, gövde, eskiz) ad verilir; "Extrude1" gibi otomatik adlar bırakılmaz.

- Biçim: `<ne>-<nerede ya da hangisi>`, kebab-case: `base-plate`, `mount-holes`, `rib-left`, `fillet-outer`.
- Program `-` kabul etmiyorsa `_` kullanılır: `base_plate`.
- Şartname satırına bağlı özelliğin adı o satırın kimliğini taşıyabilir: `d4-mount-holes`. Böylece ölçüm satırı ile
  özellik birbirini bulur.

## Parametre adları

Parametreler ifadelerde kullanıldığı için **snake_case** yazılır (ifadelerde `-` eksi işaretidir):

- `wall_thickness`, `hole_dia`, `hole_pitch_x`, `fillet_r`.
- Birim adın sonuna eklenmez; birim her zaman [units-and-axes.md](units-and-axes.md) içindeki birimdir.
- Şartnamenin boyut tablosundaki her nominal değer bir parametreye bağlanır; parametre adı tablonun
  "parametre" sütununa yazılır.

## Kimlikler

| Kimlik | Nerede | Örnek |
|---|---|---|
| `R<n>` | şartname gereksinimi | `R3` |
| `D<n>` | şartname boyut satırı | `D4` |
| `V<n>` | şartname doğrulama satırı (katı sayısı, hacim, sınır kutusu) | `V1` |
| `Q<n>` | şartnamede açık soru | `Q2` |
| `RV<tur>-<sıra>` | inceleme bulgusu | `RV2-01` |
| `DFM-<sıra>` | DFM bulgusu | `DFM-03` |

Kimlikler bir kez verildikten sonra değişmez; silinen satırın kimliği yeniden kullanılmaz.
