# Montaj ve mekanizma hareketi

[Çalışan örnek](../examples/assembly.json) kademeli sökme, bekleme, geri takma ve birbirine bağlı iki
dişli içerir. Her kare referans dünya matrisinden hesaplanır. Nesneler yerinde döner veya verilen
pivotun çevresinde dolanır. Kaydedilen anahtarlar Blender zaman çizelgesinde düzenlenebilir.

## Bir hareket tanımla

```json
{
  "source": "drive.glb",
  "output": "both",
  "frames": 72,
  "fps": 24,
  "still_at": 0.5,
  "tracks": [
    {"nodes":["InputBolt","OutputBolt"], "offset_mm":[0,0,50], "end":0.35, "back":[0.65,1]},
    {"nodes":["InputSeal","OutputSeal"], "offset_mm":[0,0,25], "start":0.12, "end":0.45, "back":[0.55,0.88]}
  ]
}
```

- `nodes` aynı hareketi paylaşan mesh veya Empty adlarıdır. Üst düğüm seçilirse alt öğeler onu izler.
  Aynı hiyerarşide hem üstü hem altı sürmek reddedilir.
- `start`, `end` ve isteğe bağlı `back` değerleri 0 ile 1 arasındadır. İlk kare 0, son kare 1 olur.
  `end` ile geri dönüşün başlangıcı arasında poz korunur. Geri dönüşsüz negatif öteleme için işareti değiştir.
- `offset_mm` dünya eksenlerinde XYZ vektörüdür. Dönme için `axis`, `pivot_mm` ve `degrees` birlikte
  kullanılır. Örnek eksen `[0,0,1]`. Aynı harekette önce döndürme, sonra öteleme yapılır.
  Aynı hedefe ait ayrı hareketler listedeki sırayla bileşir.
- `ease` varsayılanı `smooth`, sabit açısal hız için `linear`. Kamera turu için ayrıca `orbit` eklenebilir.
- Dış dişli çiftinde eksenler paralel ve aynı yönlü olmalı. Sürücüde giriş açısını tanımla.
  İkinci düğümde aynı zamanlamayı, aynı giriş açısını ve kendi merkezini kullan.
  `"teeth":[36,24]` ile çıkış açısı giriş açısının -36/24 katı olur. İlk fazı kaynak montaj belirler.
- `output` için `still`, `animation` veya `both` seç. `still_at` 0 ile 1 arasında bir poz seçer.
  `frames` 2 ile 1200, `fps` 1 ile 120 arasında tam sayıdır. Hızlı dönüşte kare sayısını artır.
  Numaralı PNG'ler `frames/` altında kalır. FFmpeg H.264 ile sessiz MP4 üretir ve kareleri yeniden çözer.

Bunlar rijit hareket tarifleridir. CAD kısıtları, çarpışma, kuvvet, tork veya dinamik davranış çözülmez.
