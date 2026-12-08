# Fusion 360 · kurallar ve gelenekler

> Durum: taslak. Kaynak: fusion360-mcp-server (`README.md`, `AGENTS.md`, `src/fusion360_mcp/tools.py`,
> `addon/server/command_handler.py`, commit `19b9f1e`) ve Autodesk Fusion API belgesi. Bu makinede denenmedi.

Amaç: Fusion 360 ile çalışırken birim, eksen, adlandırma ve parametre geleneklerini sabitlemek.

## Birimler

- Araçlara verilen bütün uzunluklar ve dönen bütün uzunluklar **cm**. README: "All Fusion API units are
  centimeters (Fusion's internal unit)". `AGENTS.md`: "Units are centimeters. Fusion's internal API uses cm, not mm."
- Autodesk API: uzunluklar her zaman cm, açılar her zaman radyan; sayı olarak verilen değer iç birim (cm)
  sayılır, metin olarak verilen değer belgenin birimiyle okunur
  ([Basic Concepts](https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/BasicConcepts_UM.htm)).
- Dönüşüm: mm → cm için 10'a böl. 40 mm → `4.0`, Ø8 mm → `diameter=0.8`, yarıçap 4 mm → `radius=0.4`.
- Raporu mm ile yaz, yanına aracın cm değerini koy.
- Birimi kendisi alan araçlar: `create_parameter` (`unit`: `mm`, `cm`, `in`, `deg`, boş = birimsiz),
  `set_parameter` (parametrenin kendi birimi), `create_box_parametric` (`'56 mm'` gibi ifade),
  `import_mesh` (`mm`/`cm`/`m`/`in`/`ft`) (kaynak: `tools.py`, README).
- Araçların açı parametreleri **derece**: `draw_arc` `sweep_angle` ("Sweep angle in degrees"), `revolve`
  `angle` (0.1 ile 360), `add_dimension` ("cm for distances, degrees for angles"), `draft_faces`,
  `create_construction_plane`, `create_ucs` (kaynak: `tools.py`). Fusion API'nin kendisi radyan kullanır;
  eklenti dereceyi çevirir (`math.radians` ya da `"<açı> deg"`, kaynak: `command_handler.py` `draw_arc`,
  `revolve`, `draft_faces`, `create_ucs`). Doğrudan API kodu yazarken (`execute_code`) açı radyan, uzunluk cm.
- Mutasyon yanıtlarındaki `deltas` kütleyi gram olarak verir (`mass_g_*`, kaynak: `AGENTS.md`).

## Eksenler ve düzlemler

- Eskiz düzlemleri: `xy`, `yz`, `xz`, istenirse `z_offset` (cm) ile kaydırılmış (kaynak: `create_sketch` şeması).
- Çizim araçları "en son eskize" çizer (`draw_rectangle`, `draw_circle` ...: "in the most recent sketch").
- `draw_rectangle` köşeden çizer: `origin_x/y` bir köşe, karşı köşe `origin + (width, height)`
  (kaynak: `command_handler.py`). Ortalanmış blok istiyorsan `origin = -genişlik/2`.
- `create_hole` merkezini model koordinatında (`center_x`, `center_y`, cm) alır (kaynak: `tools.py`).
- Fusion'ın ekranda hangi ekseni "yukarı" gösterdiği bir kullanıcı tercihidir; araçlar model koordinatıyla
  çalışır. Açık: Windows'ta varsayılan yukarı ekseni yayında bakılacak.

## Adlandırma

- Her gövdeyi ve eskizi açıkça adlandır (kaynak: `AGENTS.md` "Name everything").
- Adla erişim `body_index`'ten iyidir (`AGENTS.md` "body_name preferred over body_index").
- Gövde adı `rename_body` ile verilir; araç kök ve bütün bileşenlerde arar (README).
- Ad biçimi hub kuralına uyar: `shared/naming.md`.

## Parametreler

- Kullanıcı parametresi: `create_parameter` (ad, değer, birim), `set_parameter`, `get_parameters`,
  `delete_parameter` (README "Parameters").
- Parametreye bağlı geçmişli kutu: `create_box_parametric`, `length/width/height` için sayı (cm) ya da ifade
  (`"boxL"`, `"outer - 2*wall_t"`) (README).
- `create_box`, `create_cylinder` ... geçmişsiz (TemporaryBRepManager) primitiflerdir: parametreye bağlanmaz
  (README "Direct Primitives").
- Tasarım tipi parametrik olmalı; `get_design_type` ile kontrol, gerekirse `set_design_type parametric`
  (README "Design Type Safety").

## Dışa aktarma

- `export_step`, `export_stl`: `body_name` zorunlu, `file_path` verilmezse varsayılan `~/Desktop/<ad>.step`
  ya da `.stl` (Windows'ta `%USERPROFILE%\Desktop`) (kaynak: `tools.py`, `command_handler.py`).
- `export`: biçimi `format` ya da dosya uzantısından seçer; STL ve STEP `body_name` ister, F3D bütün tasarımı
  yazar (README, `tools.py`).
- Dosya yolunu her zaman açıkça ver ve yanıttaki `file_path`'i rapora yaz.
- Ayrıntı: `skills/step-exchange/SKILL.md`.
