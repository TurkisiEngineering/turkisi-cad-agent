# skills

Skill'ler ajanın izlediği yöntemlerdir. Biçim: Agent Skills (`SKILL.md`). Claude Code, Codex ve Antigravity
aynı skill'i okur; `tools/sync.py` her skill'i `.claude/skills/` ve `.agents/skills/` altına kopyalar.

## Bir skill'in anatomisi

```
skills/<skill-adı>/
  SKILL.md        frontmatter + kısa yöntem
  references/     ayrıntılı başvuru belgeleri, gerektiğinde okunur
  scripts/        yardımcı betikler
  assets/         şablon, görsel gibi dosyalar (gerekirse)
```

## Kurallar

- `name` klasör adıyla aynıdır, kebab-case.
- `description` İngilizce yazılır: skill'in ne yaptığı ve "Use when ..." ile ne zaman kullanılacağı.
  Doğal düştüğü yerde Türkçe tetikleyici kelimeler eklenir. En çok 1024 karakter.
- `SKILL.md` gövdesi 500 satırın altında kalır; ayrıntı `references/` içine gider.
- Gövde bölümleri: Ne zaman kullanılır, Girdi, Adımlar, Doğrulama, Tuzaklar, İlgili bilgi kartları.
- Skill içinden başka dosyaya depo kökünden yol ile işaret edilir (örnek: `knowledge/INDEX.md`), çünkü skill
  kopyaları başka klasörlerde de durur.
- Testler ve değerlendirmeler skill klasörüne değil `tests/` altına konur.

## Skill listesi

Bootstrap: [using-cad-agent](using-cad-agent/SKILL.md)

Program skill'leri: [cad-solidcraft](cad-solidcraft/SKILL.md), [cad-build123d](cad-build123d/SKILL.md),
[cad-freecad](cad-freecad/SKILL.md), [cad-fusion360](cad-fusion360/SKILL.md)

Programdan bağımsız: [design-spec](design-spec/SKILL.md), [cad-verify](cad-verify/SKILL.md),
[design-review](design-review/SKILL.md), [dfm-review](dfm-review/SKILL.md),
[step-exchange](step-exchange/SKILL.md), [render-views](render-views/SKILL.md),
[technical-drawing](technical-drawing/SKILL.md), [reverse-engineering](reverse-engineering/SKILL.md)
