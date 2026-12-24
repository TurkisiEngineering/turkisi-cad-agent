# Blender stüdyosu

Bir montajın STEP, GLB veya STL kopyasından ürün fotoğrafı, patlatılmış görünüş ve hareketli
sunum üretin. Sahneyi Blender'da açıp kamerayı, ışığı, yüzeyleri ve hareketleri düzenleyebilirsiniz.

[![Dişliler ve üst bağlantılar eksenleri boyunca açılmış durumda](examples/exploded.png)](examples/assembly.mp4)

[Ürün çekimi](examples/product.png) · [Montaj videosu](examples/assembly.mp4) ·
[Örnek GLB](examples/drive.glb) · [Araştırma](RESEARCH.md)

## İlk çekim

[Blender](https://www.blender.org/download/) ve Python 3.11 veya üstü gerekir.
Windows'ta standart Blender Foundation klasörü aranır. Diğer kurulumlarda Blender'ı PATH'e ekleyin
veya `BLENDER_BIN` değişkenine çalıştırılabilir dosyanın tam yolunu verin.
Komutları depo kökünde çalıştırın. Her çıktı için henüz var olmayan bir dizin seçin.

```sh
python blender/run.py blender/examples/product.json --out out/product
```

İlk örnek yalnız Blender ve Python standart kitaplığını kullanır. `out/product/still.png` ve
`out/product/scene.blend` üretilir. Blender'ın açık olması gerekmez. Komut fabrika ayarlarıyla
arka planda ayrı süreç başlatır. Kaynak dosyayı değiştirmez.

## Hareketli sunum

Video için sistemde H.264 kodlayıcılı FFmpeg bulunmalı. Alternatif olarak çalıştırıcı ortamına
`python -m pip install imageio-ffmpeg==0.8.2` kurun.

```sh
python blender/run.py blender/examples/assembly.json --out out/assembly
```

[Çekim dosyası](examples/assembly.json) 24 fps hızında 96 kare ister. Büyük dişli dönerken küçük
dişli ters yönde hızlanır. Üst bağlantılar ayrılır, iki dişli kalkar ve montaj geri kapanır.
`still.png` tam açılımı gösterir. Ses içermeyen `animation.mp4`, numaralı PNG kareleri ve
düzenlenebilir `scene.blend` aynı dizinde bulunur. Kaynak, düğümler, örnek pozlar, sahne sürümü,
ayarlar ve teslim dosyalarının SHA-256 özetleri `manifest.json` içinde tutulur.

`blender.log`, ara dosyalar ve sahne çalışma alanı bilgileri yerel yollar içerebilir. Paylaşmadan
önce içeriklerini kontrol edin. Hatada logu okuyun. Başarısız klasörün üzerine yazmayın.

## Kendi montajınız

1. Modeli bir iş klasörüne kopyalayın. Örneğin `out/urun/urun-r1.glb`.
2. Aynı yere `shot.json` kaydedin. İlk içerik `{"source":"urun-r1.glb"}` olabilir.
3. `python blender/run.py out/urun/shot.json --inspect --out out/urun/inspect` çalıştırın.
   Adları ve üst nesneleri kontrol edin. STL'de birim zorunludur. STEP için ayrı Python ortamında
   `cadquery==2.8.0` gerekir. STEP dönüştürme CLI üzerinden yerelde yapılır.
4. İlgili ayarları seçin. [CAD aktarımı](docs/cad.md), [kamera ve ışık](docs/studio.md),
   [PBR ve yüzey](docs/surface.md), [hareketler](docs/motion.md).
5. `python blender/run.py out/urun/shot.json --out out/urun/render` ile üretin.
   CAD teslimi için [iş akışını](../shared/workflow.md) çekimden önce başlatın.
   [Bağımsız incelemeyi](docs/review.md) son dosyalarda yapın.

Örnek montajı sıfırdan oluşturmak için Python 3.12 ve CadQuery 2.8.0 ortamında
`python blender/examples/drive.py out/fixture` çalıştırın. Çıktı `drive-r1.step` olur.
Örnek GLB, bu STEP dosyasının `--inspect` ile üretilen `transfer.glb` kopyasıdır.
Profil ve sayılar yazılım denemesi için seçildi. Kinematik kullanıcı tanımlı rijit hareketleri gösterir.
CAD bağlantılarını çözmez ve çarpışmasızlık, dayanım veya üretilebilirlik onayı vermez.

## Ajan kullanımı

Yalnız uygun istekte [konu dizinini](INDEX.md) açın. Örneğin `python blender/context.py cad motion`
beceri metnini ve iki kartı getirir. Genel kayıtlar ve otomatik MCP yapılandırmaları bu modülü yüklemez.
Açıkça istenirse [yerel stdio sunucusu](docs/mcp.md) hazırlanmış GLB ve STL işleri için iki araç sunar.
[Test komutları ve inceleme](docs/review.md) ayrı belgelenmiştir.
