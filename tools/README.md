# tools

Python 3.11 veya üzerinin standart kütüphanesi kullanılır.

## workflow.py ve evidence.py

```sh
python tools/workflow.py plan --task model --outputs step
python tools/workflow.py plan --task existing --outputs measure
python tools/workflow.py check out/braket
```

`workflow.py` görev sırasını ve devir kayıtlarını yönetir. `evidence.py` kanıt dosyalarını okur,
sayısal karşılaştırıcıyı çalıştırır ve SHA-256 özetlerini hesaplar.
[İş akışı kılavuzu](../shared/workflow.md) iş açma, rol atama, revizyon ve teslim koşullarını açıklar.
Kaynaklarda değişiklikten sonra `python -m unittest discover -s tests -v` ile yazılım testlerini koş.

## sync.py

```
python tools/sync.py          # üretilen her şeyi yeniden yazar
python tools/sync.py --check  # hiçbir şey yazmaz; eksik, farklı ya da artık dosya varsa 1 ile çıkar
```

Ürettikleri:

| Çıktı | Kaynak |
|---|---|
| `.claude/skills/<ad>/`, `.agents/skills/<ad>/` | `skills/<ad>/` (gerçek kopya, sembolik bağ değil) |
| `.claude/agents/<ad>.md`, `.agents/agents/<ad>.md` | `agents/<ad>.md` |
| `.codex/agents/<ad>.toml` | `agents/<ad>.md` (name, description, developer_instructions) |
| `.mcp.json`, `.codex/config.toml`, `.agents/mcp_config.json` | `programs/*/mcp.json`, yalnız `"status": "active"` |
| `registry.json` | bütün katmanların frontmatter'ı |
| `README.md` ve `knowledge/INDEX.md` içindeki tablolar | `BEGIN GENERATED` / `END GENERATED` işaretleri arası |

Üretilen Markdown dosyalarına frontmatter'dan hemen sonra bir "GENERATED" yorumu eklenir; `registry.json` içinde
bu not `"_generated"` anahtarındadır; MCP ayar dosyalarına ek anahtar yazılmaz (araçların şemasına uysun diye). Kaynağı silinen skill ya da ajan kopyaları yalnız şu klasörlerin içinden
silinir: `.claude/skills`, `.agents/skills`, `.claude/agents`, `.agents/agents`, `.codex/agents`.

MCP ortam değişkenleri (`env`) için üretilen biçim (`${AD}` ve Codex `env_vars`) ilk sunucu etkinleştirilirken
yayında doğrulanacak.

## validate.py

```
python tools/validate.py
```

Kontroller: skill frontmatter'ı (`name` = klasör, kebab-case, `description` en çok 1024 karakter, gövde en çok
500 satır), bilgi kartı frontmatter'ı (`id` = dosya adı, `domain` = klasör), program dosya seti ve `mcp.json`,
ajan frontmatter'ı, `status` değerleri, `AGENTS.md` boyutu (en çok 150 satır, 16 KB), elle yazılan Markdown
dosyalarında göreli bağlantılar, uzun tire ve orta tire yasağı. Sonunda katman başına sayı ve stub sayısı yazar.

`templates/` ve `knowledge/00-meta/card-template.md` gerçek skill ya da kart sayılmaz.
Markdown denetimi depo kökünü ve kaynak dizinlerini kapsar. Yerel sanal ortam ve CAD işleri taranmaz.
