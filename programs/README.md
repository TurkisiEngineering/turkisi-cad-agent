# programs

Her CAD programı için bir adaptör klasörü. Adaptör, ajanın o programla nasıl konuşacağını ve sonucu nasıl
doğrulayacağını tek yerde toplar.

## Sabit dosya seti

Her program klasöründe şu dosyalar bulunur (`tools/validate.py` kontrol eder):

| Dosya | Görevi |
|---|---|
| `PROGRAM.md` | program kartı: frontmatter (`name`, `title`, `status`, `route`, `units`, `skill`) ve kısa tanım |
| `mcp.json` | MCP sunucusunun araçtan bağımsız tanımı |
| `install-windows.md` | Windows kurulumu |
| `smoke-test.md` | kurulumdan sonra ilk test |
| `conventions.md` | birimler, eksenler, adlandırma, parametreler |
| `known-traps.md` | bilinen tuzaklar |
| `verify.md` | modelde ölçüm ve doğrulama yolu |
| `examples/README.md` | doğrulanmış örnekler |

## mcp.json

```
{"name": "...", "status": "stub", "transport": "stdio | http", "command": ..., "args": [...],
 "url": ..., "env": [yalnız değişken adları], "source": "...", "note": "..."}
```

`tools/sync.py` bu dosyalardan `.mcp.json`, `.codex/config.toml` ve `.agents/mcp_config.json` üretir.
Yalnız `"status": "active"` olan sunucular yazılır. Bir sunucu yayında test edilmeden `active` yapılmaz.

## route

- `mcp`: ajan programı MCP sunucusu üzerinden sürer.
- `python`: ajan Python betiği yazar ve çalıştırır, MCP gerekmez.
- `mcp+python`: ikisi birlikte.

## Beşinci programı eklemek

1. `templates/program-template/` klasörünü `programs/<program>/` olarak kopyala.
2. `PROGRAM.md` ve `mcp.json` dosyalarını doldur, `status` değerlerini `stub` bırak.
3. `skills/cad-<program>/` skill'ini `templates/skill-template/` şablonundan oluştur.
4. `AGENTS.md` yönlendirme tablosuna bir satır ekle.
5. `python tools/sync.py` ve `python tools/validate.py` çalıştır.

## Programlar

- [solidcraft](solidcraft/PROGRAM.md)
- [build123d](build123d/PROGRAM.md)
- [freecad](freecad/PROGRAM.md)
- [fusion360](fusion360/PROGRAM.md)
