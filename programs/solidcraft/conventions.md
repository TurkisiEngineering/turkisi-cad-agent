# SolidCraft · kurallar ve gelenekler

> Durum: draft. Kaynak: SolidCraft `docs/mcp.md` ve `skills/solidcraft-modeling/reference.md`; işaretli satırlar
> bu makinede 0.53.0 ile denendi (8 Aralık 2026).

Amaç: SolidCraft ile çalışırken birim, eksen, adlandırma ve parametre geleneklerini sabitlemek.

## Birimler

- Uzunluk mm. Bir sayı alanı ifade de alır: `"L/2 - 10"`. Birim eki çalışır: `"16 in"` = 406.4 mm,
  `"30 mm"`; `measure` yine mm verir (kaynak: modeling reference).
- Açı ifadelerde birimle yazılır: `"30 deg"`.
- `measure` hacmi `volume_mm3`, alanı `area_mm2`, kütleyi `mass_g` olarak verir (bu makinede denendi).
- Kütle, gövdeye malzeme atanmadıysa `Default` malzemenin 1.29 g/cm³ yoğunluğuyla hesaplanır (bu makinede denendi):
  bu kütleyi rapora yazma. Hub kuralı: kütle yalnız kaynaklı yoğunlukla (`shared/units-and-axes.md`).

## Eksenler ve düzlemler

Z yukarı, hub kuralıyla aynı. Eskiz düzlemlerinde eskizin (x, y) değerleri dünyada şuraya düşer
(kaynak: modeling reference):

| `plane` | eskiz x | eskiz y | normal |
|---|---|---|---|
| `"XY"` | +X | +Y | +Z |
| `"XZ"` | +X | **-Z** | +Y |
| `"YZ"` | +Y | +Z | +X |

- `XZ` düzleminde z yüksekliğindeki bir şey eskizde **y = -z** noktasına çizilir.
- Üst yüz eskizi: `{"plane":"XY","offset":"T"}`.
- Parçayı orijine ortala (tabanı Z=0'da): desenler ve aynalar ana düzlemlerden çalışır. Kutu için
  `solid.box {"center":[0,0,"T/2"]}` (bu makinede denendi).

## Adlandırma

- Her özelliğe `name` ver (`"name":"Hole"`), adlar eskizler ve özellikler arasında tekil olsun.
- `name` özelliği adlandırır, gövdeyi değil. Gövde adı `body_name` ile verilir, yoksa `Body1`, `Body2` olur
  (kaynak: modeling reference; `body_name` bu makinede denendi).
- Aynı `body_name` ikinci kez verilirse sessizce `Body1` gibi yeniden adlanır (kaynak: checking skill).
- Hub dosya adları: `shared/naming.md`.

## Parametreler

- Parametre ekle: `parameters.add {"name":"L","expression":"40 mm"}`. Sayı (birimsiz) parametre:
  `{"name":"n","expression":"6","unit":""}` (kaynak: modeling reference).
- Bir ölçü parametreyi izlemeliyse alanına ifade yaz: `"position":[0,0,"T"]`. Düz sayı parametreyi izlemez.
- Kenar ve yüz seçimleri (`edges:[[x,y,z]]`) yalnız düz sayı alır; bir kez çözülür, sonra kenarı izler.
- Tek değişiklik: `set_parameter`; birkaç değişiklik: bir `batch` içinde `parameters.change` adımları.
- Kayıtlı tasarımda başka ölçü: `solidcraft-cli eval parca.sc --param D=10` (bu makinede denendi).

## Dışa aktarma

- Komut satırı: `solidcraft-cli run betik.json --out parca.step --save parca.sc` (bu makinede denendi).
  `--out` uzantıya göre yazar: `.step`, `.stl`, `.3mf`, `.obj`; birkaç kez verilebilir (kaynak: modeling reference).
- `.sc` SolidCraft'ın kendi tasarım dosyasıdır, parametreleri tutar.
- MCP: `export {path}` ve `save {path}` (kaynak: modeling skill). Sunucu yalnız izinli klasörlere yazar (tasarımın
  klasörü, `--allow-path DIR`, kendi geçici klasörü; kaynak: `docs/mcp.md`). Bu hub'da iş klasörü `out/<parca-adi>/`
  (`shared/output-format.md`); ajan oraya yazamıyorsa nedeni budur.
- 3B baskı: gövdeyi baskı yüzüne yatırmak için `body.print_face` ve `file.export {"lay_on_print_faces":true}`
  (kaynak: modeling skill, bu makinede denenmedi).
