# Çıktıyı kontrol et

1. Özgün istek, kaynak dosya ve revizyonu doğrula. `manifest.json` içindeki kaynak SHA-256 özetiyle
   karşılaştır. Kaynak özel bir CAD biçimindeyse aynı revizyondan üretilen sunum kopyasını ayrıca eşleştir.
2. Blender'da `scene.blend` dosyasını otomatik betikleri kapatarak yeniden aç. Kök, parça sayısı, ilk
   dönüşümler, eksenler ve malzemeleri karşılaştır. Üst-alt bağlantısı kaybolmuşsa teslim etme.
3. PNG'yi aç. Kadraj, temas gölgesi, ayrışma, yüzey, parça adları ve beklenen pozu incele.
   MP4'ü oynat, süre ve kare sayısını doğrula. Başlangıç, uç konumlar, ara kareler ve bitişi kontrol et.
   Donmuş hareket, kayma veya kırpılma varsa yeniden üret. Tam turda son kare ile ilk kareyi çoğaltma.
4. Dişli örneğinde her karede `36 * Δθ₁ + 24 * Δθ₂` sıfıra yakın kalmalı. Başlangıç fazı ve mekanik
   kavrama ayrıca incelenir. Anahtar karelere bakarak fiziksel geçerlilik iddia etme.
5. [Teslim akışında](../../shared/workflow.md) bağımsız inceleyici kanıtları `OUTPUT_REVIEW_R<n>.md`
   içinde istenen `## render` ve `## animation` başlıkları altında kaydeder. Üretici onay veremez.
   Son kararı `python tools/workflow.py check out/<iş>` ile kontrol et. `READY` ve çıkış kodu 0 gerekir.

## Yazılım testi

İlk iki komut yalnız standart kitaplığı kullanır. Canlı testler için Blender, Python 3.12 ve belirtilen
paketler gerekir. Testler depo kökünde çalışır.

```sh
python -m unittest discover -s tests
python -m unittest discover -s blender/tests
python -m pip install cadquery==2.8.0 mcp==1.30.0 imageio-ffmpeg==0.8.2 pillow
python blender/tests/live.py
python -m blender.tests.test_mcp
```

Canlı test STEP'te birim ve konumu, kısa montaj filminde piksellerin hareketini ve dosya özetlerini
kontrol eder. Kaydedilen sahneyi yeniden açar ve her karede dünya matrisleri ile kadrajı sınar.
Yalnız örnek montajın tam çıktısını incelemek için `python blender/tests/live.py out/assembly` çalıştır.
Bu testte örneğin parça adları, açılar ve hareketleri sabittir. Başka montaja uygulama.
