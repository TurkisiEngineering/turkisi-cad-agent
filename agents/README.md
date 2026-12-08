# agents

Tasarım döngüsündeki roller. Her rol bir Markdown dosyasıdır; `tools/sync.py` bunları `.claude/agents/`,
`.agents/agents/` ve `.codex/agents/` altına kopyalar. Dosyanın gövdesi o aracın alt ajanına sistem talimatı
olarak verilir; bu yüzden gövde ajana doğrudan hitap eder ("Sen ölçücüsün ...").

## Döngü

```
spec-writer → cad-modeler → verifier → design-reviewer
verifier: KALDI          → cad-modeler'a geri döner
design-reviewer: REVISE  → cad-modeler'a geri döner (en çok 3 tur, sonra kullanıcıya)
design-reviewer: APPROVED → dfm-reviewer → drafter / renderer
```

1. **spec-writer** isteği tasarım şartnamesine çevirir.
2. **cad-modeler** şartnameyi seçilen programda modeller (yalnız o programın skill'i).
3. **verifier** modeli şartnameye göre ölçer, yalnız ölçülmüş değerleri raporlar.
4. **design-reviewer** modeli bağımsız inceler: APPROVED ya da REVISE. REVISE en çok 3 tur sürer; sonra kullanıcıya dönülür.
5. **dfm-reviewer** onaylanan modeli üretim yöntemine göre inceler.
6. **drafter** teknik resmi, **renderer** görselleri üretir.

## Devir sözleşmesi

Roller birbirine yalnız iş klasöründeki (`out/<parca-adi>/`) dosyalarla iş devreder; sohbet geçmişine güvenilmez.
Biçimler: `shared/output-format.md`.

| Rol | Okur | Yazar | Sonraki rol |
|---|---|---|---|
| spec-writer | kullanıcının isteği | `DESIGN_SPEC.md` | cad-modeler |
| cad-modeler | `DESIGN_SPEC.md`, son `REVIEW_R<k>.md`, son `VERIFY_R<n>.md` | `<parca-adi>-r<n>.*`, `MODEL_LOG.md` | verifier |
| verifier | `DESIGN_SPEC.md`, model | `measured-r<n>.json`, `VERIFY_R<n>.md` | design-reviewer (hepsi GEÇTİ) ya da cad-modeler |
| design-reviewer | şartname, model, `VERIFY_R<n>.md`, önceki incelemeler | `REVIEW_R<tur>.md`, `views/` | dfm-reviewer (APPROVED) ya da cad-modeler |
| dfm-reviewer | şartname, model, `knowledge/INDEX.md` ve seçilen kartlar | `DFM_REVIEW.md` | drafter, renderer |
| drafter | şartname, model, `VERIFY_R<n>.md` | `<parca-adi>-r<n>-drawing.pdf`, `DRAWING_CHECK.md` | kullanıcı |
| renderer | model | `views/*.png`, `VIEWS.md` | isteyen rol ya da kullanıcı |

Alt ajan çalıştıramayan bir araçta aynı ajan rolleri sırayla üstlenir; devir dosyaları yine yazılır.

## Roller

- [spec-writer](spec-writer.md)
- [cad-modeler](cad-modeler.md)
- [verifier](verifier.md)
- [design-reviewer](design-reviewer.md)
- [dfm-reviewer](dfm-reviewer.md)
- [drafter](drafter.md)
- [renderer](renderer.md)

Her dosyanın frontmatter'ı: `name` (dosya adıyla aynı), `description` (İngilizce), `status`. Başka anahtar
eklenmez; `tools/sync.py` frontmatter'ı her araç için dönüştürür.
Gövde bölümleri: Görev, Girdi, Çıktı, Kullandığı skill'ler, Devir, Yapmaz. Rol dosyaları içinde başka dosyalara
depo kökünden yol ile (ters tırnak içinde) işaret edilir, göreli bağlantı kullanılmaz.
