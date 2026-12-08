# Fusion 360 · doğrulama

> Durum: taslak. Kaynak: fusion360-mcp-server (`README.md`, `AGENTS.md`, `src/fusion360_mcp/tools.py`,
> commit `19b9f1e`). Bu makinede denenmedi.

Amaç: Fusion 360 modelinde ölçüm yapmanın ve sonucu raporlamanın yolunu tarif etmek.
Genel ilke: `shared/measure-before-claim.md`.

## Ölçüm araçları

Bütün uzunluklar cm (README "Notes").

| Araç | Ne verir | Kaynak |
|---|---|---|
| `get_scene_info` | tasarım adı, gövdeler (hacim, alan), eskizler (profil sayısı), özellik ve zaman çizelgesi sayısı | README, `command_handler.py` |
| `get_object_info` | bir gövde için hacim, alan, yüz / kenar / köşe sayısı, bbox; bir eskiz için profil ve eğri sayısı | `command_handler.py` |
| `get_bounding_box` | gövde ya da bileşen için `min`, `max`, `size`, `center` (cm) | `tools.py` |
| `get_physical_properties` | kütle, hacim, alan, yoğunluk, kütle merkezi; `accuracy` low / medium / high / very_high | `tools.py` |
| `measure_distance` | iki varlık (ad ya da `'x,y,z'` noktası) arası en kısa mesafe | `tools.py` |
| `measure_angle` | iki varlık arası açı | README |
| `check_interference` | bileşenler arası çakışma | README |
| `create_section_analysis` | modelden kesit düzlemi | README |
| `render_view`, `export_view_sheet` | görsel kontrol (PNG, çok görünüşlü sayfa) | README |
| `deltas` (her değiştiren çağrıda) | gövde sayısı, kütle (g), bbox önce / sonra | `AGENTS.md` |

## Zorunlu kontroller

1. **Her değiştiren çağrıdan sonra** yanıttaki `ok` ve `deltas`'a bak: gövde sayısı ve kütle beklenen yönde
   değişti mi. Değişmediyse işlem bir şey yapmamıştır (`AGENTS.md`).
2. **Bir özellik bitince** `get_bounding_box` ile `size`'ı şartnameyle karşılaştır (mm → cm).
3. **Parça bitince** `get_physical_properties accuracy=high` ile hacmi, elle hesaplanan beklenen hacimle
   karşılaştır. Delik ve cep gibi kesmeler hacmi düşürmelidir; düşürmediyse kesme ıskalamıştır.
4. **Tasarım tipi**: `get_design_type` sonucu `parametric` olmalı (README).
5. **Zaman aşımı ya da hata sonrası**: tekrar denemeden önce `get_scene_info` (README, `AGENTS.md`).
6. Görsel kontrol (`render_view`) sayısal kontrolün yerine geçmez; sayısal kontrolden sonra yapılır.

Tolerans: hub'da henüz sabit bir sayı yok. Açık: `shared/measure-before-claim.md` doldurulunca buraya bağlanacak.
Duman testinde hacim için 0.01 cm³ kullanıldı ([smoke-test.md](smoke-test.md)).

## Rapor biçimi

Her ölçülen değer tabloda, kaynak araçla:

```
| Büyüklük | Beklenen | Ölçülen (araç birimi) | Ölçülen (mm) | Fark | Araç | Sonuç |
|---|---|---|---|---|---|---|
| bbox size X | 40 mm | 4.0 cm | 40.0 | 0.0 | get_bounding_box | geçti |
| hacim | 11497.35 mm³ | ... cm³ | ... | ... | get_physical_properties | ... |
```

Ölçülmeyen bir değer tabloya "ölçülmedi" diye yazılır, tahmin yazılmaz.
