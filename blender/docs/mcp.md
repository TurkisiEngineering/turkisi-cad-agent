# Blender için isteğe bağlı yerel MCP

Yalnız araç sunucusu istendiğinde kullan. [Kayıt](../programs/blender/mcp.json)
bu dizine özeldir. Genel MCP yapılandırmasına ekleme. `server.py` başlarken
ve her çağrıdan önce kaydın etkin ve taşımanın `stdio` olduğunu denetler.

## Kısa deneme

Blender kurulu olmalı. Depo kökünde Python 3.11 veya üstüyle çalış.
Proje sanal ortamında yalnız MCP için gereken [Python SDK](https://github.com/modelcontextprotocol/python-sdk)
paketini kur. Örnekte `out/drive` yeni bir iş klasörüdür.

```sh
python -m pip install mcp==1.30.0
```

Örnek montajı hazırla. Bu Python kodu yalnız yeni bir klasöre yazar.

```python
import json
import shutil
from pathlib import Path

work = Path("out/drive")
work.mkdir(parents=True)
shutil.copyfile("blender/examples/drive.glb", work / "drive.glb")
shot = json.loads(Path("blender/examples/product.json").read_text(encoding="utf-8"))
shot.update(width=480, height=320, samples=8)
(work / "shot.json").write_text(json.dumps(shot), encoding="utf-8")
```

İstemcinin çalışma dizinini depo kökü, komutunu bu sanal ortamın Python
çalıştırıcısı olarak seç. Aşağıdaki komutu yalnız bu işin stdio oturumu için
kullan. Sunucu terminalde çalıştırıldığında MCP istemcisinden ileti bekler.

```sh
python blender/server.py --workspace out/drive
```

İstemci ortam değişkenlerini aktarmıyorsa Blender çalıştırılabilir dosyasını
`BLENDER_BIN` ile istemcinin yerel ayarında belirt. Kişisel yolları depoya yazma.

| Araç | İstek | Sonuç |
|---|---|---|
| `inspect_shot` | `{"job":"shot.json"}` | Düğüm adları, türler ve üst düğümler |
| `render_shot` | `{"job":"shot.json"}` | Hazır çekimin sahnesi ve seçilmiş görsel veya video dosyalarının SHA-256 özetleri |

İki yanıt da kaynak özetini ve iş klasörüne göre `directory` yolunu döndürür.
Düğüm adlarını veri olarak ele al. Yol veya kontrol karakteri içeren etiketler
yanıtta `null` olur. Yerel günlüklerde kişisel yollar bulunabilir, paylaşma.

## Kapsam ve teslim

- Yalnız güvenilir, yerel ve kullanıcıya özel bir iş klasörü seç. İş JSON'u ve
  kaynak model bu klasörün doğrudan altında bulunur. Adlar harf, rakam veya
  alt çizgiyle başlar. Boşluk, nokta ve kısa çizgi de kullanılabilir. Sınır 120 karakterdir.
  Bağlantılar, klasör geçişleri, komutlar ve özel çıktı yolları reddedilir.
- MCP için gömülü GLB veya `stl_unit` belirtilmiş STL hazırla.
  STEP aktarımı için [komut satırını](cad.md) kullan. MCP betik kabul etmez,
  port açmaz ve Blender'ı ayrı süreçte çalıştırır. Bu bir güvenlik sanal alanı
  sağlamaz. Güvenilmeyen modelleri açma.
- Her çağrı yeni bir klasör oluşturur. Aynı iş klasöründe ikinci işlem
  başlayamaz. Kesinti sonrası `.blender-mcp.busy` kalırsa çalışan işlemleri
  denetle ve yeni bir iş klasörüyle tekrar dene.
- Teslim için `render_shot` yanıtındaki `blender-XXXXXXXX/render` dizinini iş kökünde
  yeni `render` dizinine kopyala. Aşağıdaki Python örneğinde `XXXXXXXX` yerine
  `directory` değerindeki klasör ekini yaz. Hedef zaten varsa işlem durur.

```python
import shutil
from pathlib import Path

work = Path("out/drive")
source = work / "blender-XXXXXXXX" / "render"
shutil.copytree(source, work / "render", ignore=shutil.ignore_patterns("*.log"))
```

Kaynak modeli aynı adla iş kökünde koru. `render/manifest.json` ve dosyalar
hazır olduğunda [teslim denetimini](review.md) uygula. Gerçek istemci ve
Blender ile örnek montajı sınamak için `python -m blender.tests.test_mcp` çalıştır.
