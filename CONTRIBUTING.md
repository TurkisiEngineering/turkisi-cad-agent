# Katkı rehberi

Bu depo canlı yayında, öğrencilerle birlikte dolduruluyor. Katkılar aynı kurallarla gelir.

## Temel kurallar

- **Tek kaynak.** Yalnız `AGENTS.md`, `programs/`, `skills/`, `knowledge/`, `agents/`, `shared/` ve `templates/`
  elle düzenlenir.
- **Üretilen klasörlere dokunma.** `.claude/`, `.agents/`, `.codex/`, `.mcp.json`, `registry.json` ve
  `BEGIN GENERATED` işaretleri arasındaki tablolar `python tools/sync.py` ile üretilir. Elle yapılan değişiklik
  bir sonraki sync'te kaybolur ve CI'da hata verir.
- **Ölçmeden konuşmayız.** Bir boyut, hacim ya da "geçti" sonucu CAD'de ölçülmeden yazılmaz. Bilgi kartlarındaki
  her sayı birim ve kaynakla gelir. Kaynağı olmayan sayı karta girmez.
- **Uydurma yok.** Bilmediğin bir şeyi yazma. Doldurulmamış bölüm taslak olarak kalır.

## Dil kuralı

- Dosya ve klasör adları İngilizce, küçük harf, kebab-case (`snap-fits.md`, `cad-verify/`).
- Ajanın okuduğu metin İngilizce: `AGENTS.md`, `SKILL.md` frontmatter `description`, `agents/*.md` frontmatter,
  bilgi kartlarında `summary` ve `when_to_use`. Açıklamalara doğal düştüğü yerde Türkçe tetikleyici kelimeler eklenir
  (örnek: "sac metal", "kalıp", "çizim").
- İnsanın okuduğu metin Türkçe ve doğru Türkçe karakterlerle: README, bu dosya, gövde metinleri.
- Uzun tire ve orta tire kullanılmaz; yerine ":" "," ya da "·" kullanılır. Emoji kullanılmaz.
- Dosyalar UTF-8 (BOM yok), satır sonu LF.
- Frontmatter düz tutulur: `anahtar: değer` satırları, listeler yalnız `[a, b, c]` biçiminde.

## Yeni skill eklemek

1. `templates/skill-template/` klasörünü `skills/<skill-adı>/` olarak kopyala (ad kebab-case).
2. `SKILL.md` frontmatter'ında `name` klasör adıyla aynı olsun; `description` ne yaptığını ve "Use when ..."
   ile ne zaman kullanılacağını söylesin.
3. Gövdeyi 500 satırın altında tut; ayrıntıyı `references/`, betikleri `scripts/` içine koy.
4. Testleri ve değerlendirmeleri skill klasörüne değil `tests/<skill-adı>/` altına koy.
5. `python tools/sync.py` ve `python tools/validate.py` çalıştır.

## Yeni bilgi kartı eklemek

1. `templates/knowledge-card-template.md` dosyasını `knowledge/<alan>/<kart-adı>.md` olarak kopyala.
2. Frontmatter: `id` dosya adıyla, `domain` klasör adıyla aynı; `summary` ve `when_to_use` birer satır.
3. Kart tek konu anlatır. Sayılar "Sayılar" tablosunda, her satırda birim ve kaynakla.
4. "Kontrol listesi" ve "CAD'de doğrula" bölümlerini doldur, `sources` listesini güncelle.
5. `python tools/sync.py` ve `python tools/validate.py` çalıştır (INDEX.md kendiliğinden güncellenir).

## Yeni program eklemek

1. `templates/program-template/` klasörünü `programs/<program>/` olarak kopyala.
2. `PROGRAM.md` frontmatter'ını doldur (`name`, `title`, `status`, `route`, `units`, `skill`).
3. `mcp.json` içinde sunucuyu tanımla; `"status": "stub"` olarak bırak. Yalnız test edildikten sonra `"active"` yap.
4. `skills/cad-<program>/` skill'ini şablondan oluştur ve `AGENTS.md` yönlendirme tablosuna bir satır ekle.
5. `python tools/sync.py` ve `python tools/validate.py` çalıştır.

## Göndermeden önce

```
python tools/sync.py
python tools/validate.py
python tools/sync.py --check
```

Üçü de hatasız bitmeli. CI aynı kontrolleri her push ve pull request'te çalıştırır.
