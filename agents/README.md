# agents

Tasarım döngüsündeki roller. Her rol bir Markdown dosyasıdır; `tools/sync.py` bunları `.claude/agents/`,
`.agents/agents/` ve `.codex/agents/` altına kopyalar.

## Döngü

```
spec-writer → cad-modeler → verifier → design-reviewer
design-reviewer: REVISE  → cad-modeler'a geri döner (en çok 3 tur)
design-reviewer: APPROVED → dfm-reviewer → drafter / renderer
```

1. **spec-writer** isteği tasarım şartnamesine çevirir.
2. **cad-modeler** şartnameyi seçilen programda modeller (yalnız o programın skill'i).
3. **verifier** modeli şartnameye göre ölçer, yalnız ölçülmüş değerleri raporlar.
4. **design-reviewer** modeli bağımsız inceler: APPROVED ya da REVISE. REVISE en çok 3 tur sürer; sonra kullanıcıya dönülür.
5. **dfm-reviewer** onaylanan modeli üretim yöntemine göre inceler.
6. **drafter** teknik resmi, **renderer** görselleri üretir.

## Roller

- [spec-writer](spec-writer.md)
- [cad-modeler](cad-modeler.md)
- [verifier](verifier.md)
- [design-reviewer](design-reviewer.md)
- [dfm-reviewer](dfm-reviewer.md)
- [drafter](drafter.md)
- [renderer](renderer.md)

Her dosyanın frontmatter'ı: `name` (dosya adıyla aynı), `description` (İngilizce), `status`.
Gövde bölümleri: Görev, Girdi, Çıktı, Kullandığı skill'ler, Yapmaz.
