# Blender v2 için 10 araştırma

**Seçimimiz** yerel bir Blender süreci, açıkça tanımlı hareketler ve yeniden açılabilen çıktılar oldu.
[En çok yıldız alan Blender MCP örneğinde](https://github.com/ahujasid/mcp-for-blender/tree/ed60f22a78d1a30e57178622092dcb6bda0fa9e6)
çok açılı kontrol öne çıktı. Ürün ışığı için küçük bir projedeki radyo çekimi,
hareket testi içinse üretilen karede işaretin yerini ölçen bir deney daha yararlıydı.

On ayrı araştırma oturumu GitHub'daki kaynak kodlarını, beceri belgelerini, yayımlanmış örnekleri
ve mevcut test kayıtlarını inceledi. **24 Aralık 2026, UTC** tarihli GitHub API anlık görüntüsü kullanıldı.
Yıldızlar değişebilir. Tablolardaki gün, deponun son gönderim tarihidir (`pushedAt`, UTC).
Bağlantılar incelenen sürümü sabitler. Bir deponun başka bir dalına gönderim de tarihi değiştirebilir.

Bu seçki bir performans sıralaması sunmuyor. Görsel gözlemler bağlantılı örneklere dayanıyor.
Üçüncü taraf gösterilerini yerelde yeniden üretmedik. CI sonuçları ilgili projenin GitHub Actions
kayıtlarından alındı. Kaynaklardan kod veya görsel kopyalanmadı. Lisanslar depo veya belirtilen
varlık düzeyinde verildi. Aşağıdaki deneme önerilerinin bir kısmı ileride genişletilebilecek kontrollerdir.

## 1. Blender MCP ve yerel çalışma

| Kaynak | ★ | Son gönderim | Lisans | İnceleme |
|---|---:|---|---|---|
| [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender/blob/ed60f22a78d1a30e57178622092dcb6bda0fa9e6/README.md#L669) | 41.078 | 2026-12-21 | GPL-3.0 | Çok açılı inceleme, X-ray, animasyon kare şeridi. [Soket erişimi](https://github.com/ahujasid/mcp-for-blender/blob/ed60f22a78d1a30e57178622092dcb6bda0fa9e6/README.md#L418) kimlik doğrulaması gerektirmiyor. |
| [sixtysevenlf/dsh-blender-plugin](https://github.com/sixtysevenlf/dsh-blender-plugin/tree/7eebec7321620d72d9a197c329c0009b6b9bd05a) | 2.605 | 2026-12-24 | BSD-3-Clause | Eklentisiz arka plan işi, montaj kaydı ve gizli bağlantılara özel inceleme. |
| [scenario-labs/blender-plugin](https://github.com/scenario-labs/blender-plugin/blob/d3889f51cf03da23b550f94cbd8d05276398c84e/README.md#L258-L266) | 2.044 | 2026-12-23 | Eklenti GPL-3.0-or-later, beceriler MIT | Yerel HTTP, başlangıçta kapalı Python çalıştırma ve hesap gerektiren çevrimiçi hizmetler. |
| [EL4CTEO/rust-blender-mcp](https://github.com/EL4CTEO/rust-blender-mcp/tree/531d46893ca0fafb81dd072b60ead4795e48c072) | 1.729 | 2026-12-23 | Apache-2.0 | Yapılandırılmış araçlar, toplu işlemler, serbest komutları kapatma ve gerçek Blender testi. |

[Ahşap piramitte](https://github.com/ahujasid/mcp-for-blender/blob/ed60f22a78d1a30e57178622092dcb6bda0fa9e6/assets/codex-screenshot.png)
doku belirgin, kadrajda ızgara ve başka bir küp kalmış. [Rover kapağında](https://github.com/scenario-labs/blender-plugin/blob/d3889f51cf03da23b550f94cbd8d05276398c84e/docs/images/exploration-rover-foundry.png)
gövde ve lastik ayrımı güçlü. Bu kapağın yerel Blender çıktısı olduğu doğrulanamadı.
DSH'nin [düz bağlantı](https://github.com/sixtysevenlf/dsh-blender-plugin/blob/7eebec7321620d72d9a197c329c0009b6b9bd05a/docs/examples/chair-backrest/evidence/best_attach_probe.png)
ve [geçmeli bağlantı](https://github.com/sixtysevenlf/dsh-blender-plugin/blob/7eebec7321620d72d9a197c329c0009b6b9bd05a/docs/examples/chair-backrest/evidence/best_insert_probe.png)
çiftinde alt çıkıntı ancak bağlantı açıldığında seçilebiliyor.
[Deney raporu](https://github.com/sixtysevenlf/dsh-blender-plugin/blob/7eebec7321620d72d9a197c329c0009b6b9bd05a/docs/examples/chair-backrest/results.md)
dış görünüşün sınırını gösteriyor.

**v2 kararı** Kullanıcı isterse [stdio sunucusu](server.py) hazırlanan iş dosyasını inceler veya işler.
[Komut satırı aracı](run.py) aynı sabit betiği arka planda çalıştırır. Ağ dinleyicisi ve serbest Python aracı gerekmez.

## 2. Blender becerileri ve çıktı kalitesi

| Kaynak | ★ | Son gönderim | Lisans | İnceleme |
|---|---:|---|---|---|
| [arjun988/blender-skills](https://github.com/arjun988/blender-skills/blob/7b6c2b12b00c9774d4e504f785db32ce9761f250/.claude/skills/blender-director/SKILL.md) | 9.338 | 2026-12-10 | MIT | İstek türüne göre uzman beceriyi seçen tablo. Karşılaştırmalı ürün görseli serisi bulunamadı. |
| [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills/blob/04fbfe6f4e93a9c9df623144e4ba64e43645a58b/skills/blender-core/SKILL.md) | 7.325 | 2026-12-23 | MIT | Yeniden açma, ürün boyutu, doluluk ve kenar boşluğu kontrollerini ayrı kaydediyor. |
| [TiElixir/blender-anything](https://github.com/TiElixir/blender-anything/blob/6b7f37916a9d6ca59ec1fb385ed9f99f24a19459/docs/assets/examples.jpg) | 2.125 | 2026-12-24 | MIT | Oda ve avlu dizilerinde açılar tutarlı. Basit geometrilerde ölçek varsayımını açıkça belirtme fikri yararlı. |
| [viettranx/3dviz-pro-max](https://github.com/viettranx/3dviz-pro-max/blob/d077e0e68915c25be8e71d74684d3144fd1c2aca/docs/demos/showcase/coupled-gears-studio.jpg) | 1.859 | 2026-09-11 | MIT | Three.js dişli çiftinde renk ayrımı okunaklı. Şematik profil fiziksel kavramayı kanıtlamıyor. |

EL4CTEO'nun [becerisiz](https://github.com/EL4CTEO/blender-skills/blob/04fbfe6f4e93a9c9df623144e4ba64e43645a58b/docs/comparison/media/camera-1-plain.webp)
ve [becerili](https://github.com/EL4CTEO/blender-skills/blob/04fbfe6f4e93a9c9df623144e4ba64e43645a58b/docs/comparison/media/camera-1-skills.webp)
çekimlerinde ikincinin objektif yazısı ve tırtılları daha belirgin. Gövdedeki desen iri ve metalde çapraz bir iz var.
[Yayımlanmış sonuçlarda](https://github.com/EL4CTEO/blender-skills/blob/04fbfe6f4e93a9c9df623144e4ba64e43645a58b/docs/comparison/results.json)
iki kamera da 6/6, altı görevin toplamında iki grup da 54/55 aldı.
Bu eşitlik, bir ürün görselinde yüzey kalitesinin ve okunabilirliğin ayrıca incelenmesi gerektiğini gösteriyor.

## 3. CAD girişi, ölçek ve montaj ağacı

| Kaynak | ★ | Son gönderim | Lisans | İnceleme |
|---|---:|---|---|---|
| [CadQuery](https://github.com/CadQuery/cadquery/blob/5d71e5f8fefd399a12443bba4a87f6506992d7a0/cadquery/occ_impl/exporters/assembly.py#L438-L474) | 6.411 | 2026-12-21 | [Apache-2.0](https://github.com/CadQuery/cadquery/blob/5d71e5f8fefd399a12443bba4a87f6506992d7a0/LICENSE) | STEP montajını yükleyip üçgenleme toleranslarıyla GLB üretme. |
| [Mayo](https://github.com/fougue/mayo/blob/6bc23c0baeacb4578ecb413264268b9a726cd94c/doc/screenshot_3.png) | 2.389 | 2026-12-16 | BSD-2-Clause | Araç montajında seçili lastik, ağaç ve parça bilgileri eşleşiyor. |
| [Khronos glTF-Blender-IO](https://github.com/KhronosGroup/glTF-Blender-IO/blob/18ed65a97898dd0d45f31ffca26513cf3460c2a6/addons/io_scene_gltf2/blender/imp/blender_gltf.py#L75-L104) | 1.724 | 2026-12-19 | Apache-2.0 | Yerleşik içe aktarıcı glTF eksenlerini ve metreyi Blender sahnesine dönüştürüyor. |
| [Cascadio](https://github.com/trimesh/cascadio/blob/042ac2ad5cc95acae20eda17766ea060eaa1acf3/pyproject.toml#L13) | 44 | 2026-12-01 | MIT, LGPL-2.1-only ve OCCT istisnası, BSD-3-Clause | STEP verisini ayrı süreçte GLB'ye dönüştürme seçeneği. |
| [CADder](https://github.com/Peak-Design/CADder/blob/ec92ae1975fd949d2f517df1d67d1916c5517cc5/docs/images/rig.png) | 31 | 2026-11-29 | GPL-3.0 | Kilitli pensenin mafsal ve vida kontrolleri ayırt ediliyor. [UV testinde](https://github.com/Peak-Design/CADder/blob/ec92ae1975fd949d2f517df1d67d1916c5517cc5/docs/images/uv-maps.png) silindirin dama deseni gözle incelenebiliyor. |

**v2 kararı** [İçe aktarımda](studio.py) GLB'ye ikinci eksen dönüşümü uygulanmaz. Birimsiz STL için birim istenir.
Hareket ve pivot mm cinsinden girilir. Deneme montajında döndürülmüş bir üst düğümün altında iki tekrarlı
parça kullanın. Dünya konumları ve eksenlerin yanında ayrı malzeme atamalarını da kontrol edin.
Üçgenleme ve görünürlük testleri CAD ölçümünün yerine geçmez.

## 4. Patlatılmış görünüş, söküm ve montaj

| Kaynak | ★ | Son gönderim | Lisans | İnceleme |
|---|---:|---|---|---|
| [Moh4696/open-3d-skills](https://github.com/Moh4696/open-3d-skills/blob/abb53d2322de84e18c644c4fb43bbddd2cb6ca7e/examples/motor-exploded.webp) | 831 | 2026-11-30 | MIT | Three.js elektrik motorunda gövde yukarı, rotor mil boyunca açılıyor. Açıklama çizgileri okunaklı. |
| [JMG1/ExplodedAssembly](https://github.com/JMG1/ExplodedAssembly/blob/781a3ff6b4d4778f1f6df7b91a28dd3e4edbccbd/README.md) | 145 | 2024-02-24 | LGPL-2.1 | FreeCAD belgesinde yüz normalinden yön, eşzamanlı gruplar ve vidanın kendi ekseni etrafında dönüşü tarif ediliyor. |
| [zerakii12/blender-exploded-macro](https://github.com/zerakii12/blender-exploded-macro/blob/fa89bcf1f8e8d930676fd46bcaa8e59c0a0bb0df/references/frames.jpg) | 12 | 2026-12-21 | Lisans bulunamadı | Saatin metal yansımaları güçlü. Sığ alan derinliği genel montajı okumayı zorlaştırıyor. Yalnız görsel referans. |
| [BuruCebe/auto-explode](https://github.com/BuruCebe/auto-explode/blob/68cb61dbdccaeb41abe4934fc94660a8d4b89687/docs/explode.gif) | 3 | 2026-10-09 | MIT | Kumanda katmanları net ayrılıyor, koyu vidalar zeminde kayboluyor. |
| [ehsun-sh/blender-exploded-assembly-studio](https://github.com/ehsun-sh/blender-exploded-assembly-studio/blob/fa362982f67ed47013ecfb5b2a03dc61f3259112/docs/media/demo.gif) | 3 | 2026-08-30 | GPL-2.0 | Üstten kart, üç çeyrek montaj ve önden kapalı kasa açıları işlevsel. |

**v2 kararı** [Zamanlamada](shot.py) her hareketin hedefi, ekseni, başlangıcı, bitişi ve isteğe bağlı dönüşü açıktır.
Aynı dönüşümün bir üst düğümle alt parçasına iki kez uygulanmasını engelleyin.
Sabit gövdeyi, tam açılımı ve geri dönüşte ilk matrisle eşleşmeyi denetleyin.
Görsel ayrışma çarpışmasız söküme kanıt sağlamaz.

## 5. Mekanizma kinematiği

| Kaynak | ★ | Son gönderim | Lisans | İnceleme |
|---|---:|---|---|---|
| [DFKI Phobos](https://github.com/dfki-ric/phobos/blob/a613e31e8cbfcd904e002f4e3670e59d90efbe72/PhobosUR5.png) | 917 | 2026-07-14 | BSD-3-Clause | UR5 kolunda yerel eksenler ve mafsal zinciri görünür. |
| [Kinema](https://github.com/ebgenius/kinema/blob/5764b14c2fcec31edad0a5184dc10b43c86bc4fb/tests/unit/test_motion_check.py#L44-L167) | 5 | 2026-12-23 | GPL-3.0 | Eşdeğer dönüşler, hareketli referanslar ve uç noktanın yol sapması. |
| [Uni-Gear](https://github.com/Chance-Konstruktion/Uni-Gear/blob/baac4148ff1ace5d60a39c3da561a6ea9f10089c/tests/test_gear_profile.py#L50-L115) | 2 | 2026-11-05 | MIT | Geçersiz profili reddediyor. [Ekran görüntüsünde](https://github.com/Chance-Konstruktion/Uni-Gear/blob/baac4148ff1ace5d60a39c3da561a6ea9f10089c/screenshot.png) diş tipleri belirgin. |
| [Claude Mechanical Animation](https://github.com/cbevss/claude-mechanical-animation/blob/b3c769ebc7b382b8fac189f13129e264fd3d4acd/tests/test_gear_train.py#L20-L108) | 0 | 2026-12-23 | MIT | [Dört karede](https://github.com/cbevss/claude-mechanical-animation/blob/b3c769ebc7b382b8fac189f13129e264fd3d4acd/assets/previews/reducer_switch_frames.png) taşıyıcı ve gezegen izlenebiliyor, son iki yakın planda dış çember kesiliyor. |
| [Engineering CAD Fabrication](https://github.com/SaifMHAlrefay/engineering-cad-fabrication/blob/150f8b969c5684be89fbe70832dc7b03b3a0ca1f/scripts/crank_slider.py#L18-L60) | 0 | 2026-12-18 | MIT | Sonlu biyel boyunu hesaba katan krank sürgü denklemi ve ölü nokta kontrolü. |

**Karşı test** Paralel ve aynı yönde tanımlı eksenlerde dış dişliler için diş sayılarını `z`, başlangıca göre
açısal değişimi `Δθ` alın. Her karede tam turları da sayarak `z₁Δθ₁ + z₂Δθ₂ ≈ 0` koşulunu sınayın.
Başlangıcı yarım diş kaydırınca oran testi yine geçebilir. Başlangıç fazı ve gerçek temas ayrı incelenmelidir.
Krank sürgüye genişletirken ölü noktaları ve ara konumu bağımsız hesapla karşılaştırın.

## 6. Ürün ışığı, kamera ve Cycles

| Kaynak | ★ | Son gönderim | Lisans | İnceleme |
|---|---:|---|---|---|
| [earthtojake/text-to-cad](https://github.com/earthtojake/text-to-cad/blob/505e299a1bfe506a31c20a655f677c1bed951533/apps/docs/content/skills/render.md#L27-L38) | 29.311 | 2026-12-24 | MIT | Üç kontrol karesi, hızlı taslak, Cycles finali ve CPU seçeneği. Cam ve parlayan yüzeylerde önizleme de Cycles ile alınıyor. |
| [BlenderProc](https://github.com/DLR-RM/BlenderProc/blob/76bd8b82ee19489843578ff045298642197bf883/examples/advanced/urdf_loading_and_manipulation/rendered_example.png) | 3.883 | 2026-01-20 | GPL-3.0 | Robot kolunun hareketi okunuyor. Parça ayrıntıları küçük kalıyor. Poz, derinlik ve maske ek kanıt sunabilir. |
| [pearjelly/deep-blend](https://github.com/pearjelly/deep-blend/blob/a4145a451f616b506cdbb1a6d1f60f1b9a1ac099/deepblend/docs/assets/showcase/nocturne-hero.png) | 94 | 2026-12-24 | MIT | Radyodaki geniş yansıma kenarı, temas gölgesi ayakları vurguluyor. [Yakın planda](https://github.com/pearjelly/deep-blend/blob/a4145a451f616b506cdbb1a6d1f60f1b9a1ac099/deepblend/docs/assets/showcase/nocturne-detail.png) ızgara net, düğme flu. |
| [Quick Product Studio](https://github.com/Neil-Sawhney/Quick-Product-Extension-for-Blender/blob/299ff2580ce253b932822a3b84c7b6b8b9819af0/quick_product_studio/__init__.py#L168-L206) | 1 | 2026-11-20 | GPL-3.0 | [Kutuda](https://github.com/Neil-Sawhney/Quick-Product-Extension-for-Blender/blob/299ff2580ce253b932822a3b84c7b6b8b9819af0/images/example_render.png) metal kenarlar okunuyor, ön yüz karanlık. Işık gücünü sahne boyutunun karesiyle ölçekliyor. |

**v2 kararı** [Işık düzeninde](finish.py) geniş ana ışık, arka şerit ve dolgu bulunur.
Tüm karelerin dünya uzayındaki kutu köşelerini kameraya izdüşürmek, hareket boyunca tek bir kadraj ölçeği sağlar.
Montaj kontrolünde alan derinliğini kapalı tutun. Küçük vidalar ve karanlık ön yüz için ek bakış gerekebilir.

## 7. PBR, yüzeyler ve doku

| Kaynak | ★ | Son gönderim | Lisans | İnceleme |
|---|---:|---|---|---|
| [MaterialX](https://github.com/AcademySoftwareFoundation/MaterialX/blob/9c46eb27d3ec1a6d57dc140621719bef8998fe59/resources/Materials/Examples/OpenPbr/open_pbr_aluminum_brushed.mtlx) | 2.356 | 2026-12-23 | Apache-2.0 | Fırçalı alüminyumda pürüzlülük ve yönlü yansıma ayrı ayarlar. [Çaydanlıkta](https://github.com/AcademySoftwareFoundation/MaterialX/blob/9c46eb27d3ec1a6d57dc140621719bef8998fe59/documents/Images/MaterialXView_Carpaint.png) sap ve gövde yansımaları kesintisiz. |
| [Khronos glTF örnekleri](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/6927e3f720516e33929f0361d564a2c075f4b3d2/Models) | 1.225 | 2026-12-19 | [Lamba CC BY 4.0](https://github.com/KhronosGroup/glTF-Sample-Assets/blob/6927e3f720516e33929f0361d564a2c075f4b3d2/Models/AnisotropyBarnLamp/LICENSE.md), [boya CC0](https://github.com/KhronosGroup/glTF-Sample-Assets/blob/6927e3f720516e33929f0361d564a2c075f4b3d2/Models/ClearCoatCarPaint/LICENSE.md) | Lisans modele bağlı. Aynı sahnede farklı gölgelendiricileri kıyaslamak için uygun. |
| [Poly Haven eklentisi](https://github.com/Poly-Haven/polyhavenassets/tree/014da32f2e3a3ac81782451c802efbdc5a00de93) | 609 | 2026-12-01 | GPL-3.0, [varlıklar CC0](https://polyhaven.com/license) | UV bulunmayan yüzeyde kutu projeksiyonu ve gerçek doku ölçeği. |
| [Matter Library](https://github.com/Imrsv-tools/Matter-Library/blob/9f9cbe0eff12d1e29e2a337ff9848f761d022c07/LICENSE-CONTENT.md) | 0 | 2026-12-23 | Kod Apache-2.0, içerik CC0 | [Fırçalı çelikte](https://github.com/Imrsv-tools/Matter-Library/blob/9f9cbe0eff12d1e29e2a337ff9848f761d022c07/MatterLibrary/materials/engineered/metal/StainlessSteel_Brushed_Clean_Base_s001_v01.mtlx) doku yönü ve ölçeği açık parametreler. |

[Bakır lambanın iki sürümünde](https://github.com/KhronosGroup/glTF-Sample-Assets/blob/6927e3f720516e33929f0361d564a2c075f4b3d2/Models/AnisotropyBarnLamp/screenshot/anisotropy_WithWithout.jpg)
yönlü yansıma solda merkezden yayılan bir parlaklık oluşturuyor. Sağda işleme izleri görünse de parlama düzleşiyor.
[Boya küresinde](https://github.com/KhronosGroup/glTF-Sample-Assets/blob/6927e3f720516e33929f0361d564a2c075f4b3d2/Models/ClearCoatCarPaint/screenshot/screenshot.jpg)
ince tanecikler ayırt ediliyor.

**v2 kararı** İçe gelen yüzeyleri açık atama yapılana kadar koruyun.
Prosedürel pürüzlülüğü parçanın koordinatlarına bağlayın ve hareket sırasında kayma arayın.
[EL4CTEO'nun PBR adımlarına](https://github.com/EL4CTEO/blender-skills/blob/04fbfe6f4e93a9c9df623144e4ba64e43645a58b/skills/blender-pbr-materials/SKILL.md)
göre dış doku eklenirse renk için sRGB, pürüzlülük, metalik ve normal verileri için Non-Color kullanın.
Hazır görünüm ayarları ölçülmüş yüzey özellikleri sunmaz.

## 8. Mekanik modelleme, pah ve normal

| Kaynak | ★ | Son gönderim | Lisans | İnceleme |
|---|---:|---|---|---|
| [EL4CTEO modelleme betiği](https://github.com/EL4CTEO/blender-skills/blob/04fbfe6f4e93a9c9df623144e4ba64e43645a58b/skills/blender-hardsurface-modeling/scripts/apply_stack.py#L40-L90) | 7.325 | 2026-12-23 | MIT | Kesimden sonra açı sınırlı bevel, keskin kenarları koruyan ağırlıklı normal ve mevcut değiştiricileri tanıma. |
| [CAD Sketcher](https://github.com/hlorus/CAD_Sketcher/blob/6cba5414f20b0f9852edc645fe12bd954d09425a/testing/test_bevel.py#L11-L62) | 3.499 | 2026-12-02 | GPL-3.0 | Köşe merkezinin ve teğet noktalarının ayrı testleri. [Ağaçta](https://github.com/hlorus/CAD_Sketcher/blob/6cba5414f20b0f9852edc645fe12bd954d09425a/docs/content/images/part_list_assembly.png) parça ve grup ayrımı açık. |
| [Sverchok](https://github.com/nortikin/sverchok/blob/d3ba732a4bedf28333a2868144b8c412bfc7bfa4/node_scripts/SNLite_templates/demo/bezier_gear.py#L30-L51) | 2.618 | 2026-12-23 | GPL-3.0 | Yarıçap, tekrar sayısı ve faz parametreleri. Bézier diş örneği evolvent doğruluğu göstermiyor. |
| [Hardflow](https://github.com/ugulay/hardflow/blob/c8b86dd2ca8075e66d647adca187dbb0a3e955f2/docs/img/shot5-vent-radial.png) | 14 | 2026-10-18 | GPL-3.0 | Delikli plakada yarık ve cıvata dizisi okunuyor, merkez deliğin içinde çokgen izleri kalıyor. |

[Kulaklık örneğinin ilk](https://github.com/EL4CTEO/blender-skills/blob/04fbfe6f4e93a9c9df623144e4ba64e43645a58b/docs/comparison/media/headphones-1-plain.webp)
ve [ikinci](https://github.com/EL4CTEO/blender-skills/blob/04fbfe6f4e93a9c9df623144e4ba64e43645a58b/docs/comparison/media/headphones-1-skills.webp)
çekiminde metal şeritler benzer, asıl fark yastık formunda.
[Örnek montajı](examples/drive.py) üretirken gerçek geometriyle sunum için eklenen kenar efektini ayrı tutun.
Ek bevel varsayılan olarak kapalıdır. En yakın çekimde dairelerin siluetini, keskin kenarları ve yansıma kopmalarını inceleyin.

## 9. Kamera hareketi, kare dizisi ve MP4

| Kaynak | ★ | Son gönderim | Lisans | İnceleme |
|---|---:|---|---|---|
| [FFmpeg](https://github.com/FFmpeg/FFmpeg/blob/2e805fa820716a8576a967d7dd919cbc56bd5345/doc/demuxers.texi#L691-L812) | 70.313 | 2026-12-24 | [Derlemeye bağlı, LGPL-2.1+ veya libx264 ile GPL](https://github.com/FFmpeg/FFmpeg/blob/2e805fa820716a8576a967d7dd919cbc56bd5345/LICENSE.md#L84-L98) | PNG dizisini açık başlangıç numarası ve giriş kare hızıyla kodlama. |
| [Animation Nodes](https://github.com/JacquesLucke/animation_nodes/blob/e2c208acae6a6649644d52853549dfebd5ac478e/animation_nodes/algorithms/interpolations/test_implementations.py#L11-L102) | 2.399 | 2026-07-07 | [GPL-3.0+](https://github.com/JacquesLucke/animation_nodes/blob/e2c208acae6a6649644d52853549dfebd5ac478e/license.txt) | Başlangıç, bitiş ve ara değerlerde interpolasyon sınaması. |
| [Blender Python Toolkit](https://github.com/AleBrito124356/blender-python-toolkit/blob/c949c8d761e2182145fff570fbb600c1588ec278/tests/blender/test_turntable.py#L11-L56) | 3 | 2026-11-02 | MIT | MP4'ü yeniden açma. [Şişede](https://github.com/AleBrito124356/blender-python-toolkit/blob/c949c8d761e2182145fff570fbb600c1588ec278/docs/gallery/turntable.jpg) kapak ve gölge okunuyor, omuzda çokgenler belirgin. |
| [Turntable Studio](https://github.com/BuruCebe/turntable-studio/blob/e53367cbc681f1b007a589a5a2d87d562f3eb74b/turntable_studio/__init__.py#L234-L269) | 3 | 2026-10-06 | MIT | [36 karelik döngüde](https://github.com/BuruCebe/turntable-studio/blob/e53367cbc681f1b007a589a5a2d87d562f3eb74b/docs/demo.gif) 1, 10, 19 ve 36. karede siluet ve yansıma okunuyor, geniş boşluk kalıyor. |

**v2 kararı** Sıfırdan başlayan kare sayacı `i` ve kare sayısı `N` için tam turda `360 × i / N`,
montaj ilerlemesinde `i / (N - 1)` kullanılır. Böylece kamera başlangıç konumunu sona kopyalamaz,
montaj ise tam olarak hedefe varır. PNG dizisi korunur. [Kodlayıcı](run.py) H.264 için çift piksel boyutuyla
çalışır ve bitmiş videoyu yeniden çözerek kare sayısını denetler.

## 10. İsteğe bağlı yükleme ve regresyon testleri

| Kaynak | ★ | Son gönderim | Lisans | İnceleme |
|---|---:|---|---|---|
| [Agent Skills](https://github.com/agentskills/agentskills/blob/83021e2be457a9b6679148719c1f6074f0ad975e/docs/specification.mdx#L216-L231) | 28.388 | 2026-11-04 | [Kod Apache-2.0, belgeler CC BY 4.0](https://github.com/agentskills/agentskills/blob/83021e2be457a9b6679148719c1f6074f0ad975e/README.md#L57-L59) | Keşif sırasında ad ve açıklama yüklenir. Becerinin gövdesi ve kaynakları ihtiyaç anında okunur. |
| [Khronos aktarım testleri](https://github.com/KhronosGroup/glTF-Blender-IO/blob/18ed65a97898dd0d45f31ffca26513cf3460c2a6/tests/test/test.js#L1426-L1460) | 1.724 | 2026-12-19 | Apache-2.0 | Düğüm, hareket kanalı, örnek sayısı ve interpolasyon denetleniyor. [Aynı commit'in CI testi geçti](https://github.com/KhronosGroup/glTF-Blender-IO/actions/runs/50812060463). |
| [dcc-mcp-blender](https://github.com/dcc-mcp/dcc-mcp-blender/blob/6bf4235f053abdaeeb6f79e500650f814f174852/tests/e2e/test_pose_keyframe_render_e2e.py#L218-L278) | 94 | 2026-12-24 | MIT | PNG'yi açıp kırmızı işaretin soldan sağa geçtiğini sınar. [İncelenen CI kaydında](https://github.com/dcc-mcp/dcc-mcp-blender/actions/runs/51544439739) Blender 4.5.13 ve 5.2.1 Windows ile Linux'ta geçti. macOS atlandı. |
| [SceneTrace](https://github.com/DustinHanke/SceneTrace/blob/d29a974860f97b5cb0cedeea799d958cd68edf77/.github/workflows/ci.yml#L43-L58) | 7 | 2026-08-19 | MIT | Bilerek bozulan sahnenin yakalanmasını bekliyor. [Sınamada](https://github.com/DustinHanke/SceneTrace/actions/runs/32249108488) Linux geçti, Windows başarısız oldu. |

**Deneme önerileri**

1. Blender becerilerini ve MCP kaydını genel keşif dizinlerinden uzak tutun. Ayrı bir süreçte
   `open` ve `os.scandir` olaylarını izleyin. Ölçüm, STEP, teknik resim ve standart CAD görünüşü
   planları sırasında `blender/` altından okuma yapılmadığını kontrol edin.
2. [Gerçek Blender'ı arka planda çalıştıran örnekteki](https://github.com/dcc-mcp/dcc-mcp-blender/blob/6bf4235f053abdaeeb6f79e500650f814f174852/.github/workflows/e2e.yml#L301-L308)
   gibi betik hatalarını süreç çıkış koduna yansıtın. Kaynak özetini, Blender sürümünü ve çıktı listesini saklayın.
3. İlk, orta, tam açılım ve son kareyi açın. Duran gövdeyi ve hareketli parçayı ayrı izleyin.
   Donmuş görüntü, yanlış dönüş yönü, tek kare eksiği veya kırpılmış parça içeren olumsuz örnekler kullanın.
   Son onayda istekle eşleşmeyi, okunabilirliği ve tasarımın sınırlarını bağımsız inceleyin.
