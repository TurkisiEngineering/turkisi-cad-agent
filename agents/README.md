# Ajanlar ve devirler

Ana ajan işi yönlendirir. [İş akışı](../shared/workflow.md) görev seçimini, komutları ve düzeltme döngüsünü
tanımlar. Bu tablo hangi rolün hangi kanıtı ürettiğini gösterir. Roller `out/<parca-adi>/` içindeki dosyalarla
haberleşir. Her rol yalnız kendi çıktısını yazar. `WORKFLOW.json` kaydını koordinatör araçla yönetir.

| Aşama | Rol | Girdi ve teslim |
|---|---|---|
| `intake` | [reverse-analyst](reverse-analyst.md) | Özgün kaynakları değerlendirir. `RE_INTAKE.md` ve `PARAM_TABLE.md` yazar. |
| `spec` | [spec-writer](spec-writer.md) | `REQUEST.md` ve varsa kaynak analizinden `DESIGN_SPEC.md` oluşturur. |
| `model` | [cad-modeler](cad-modeler.md) | Şartname ve önceki bulgulardan yeni revizyonu ve `MODEL_LOG.md` dosyasını üretir. |
| `verify` | [verifier](verifier.md) | Sabit revizyonu ölçer. `measured-r<n>.json` ve `VERIFY_R<n>.md` yazar. |
| `review` | [design-reviewer](design-reviewer.md) | Özgün isteği ve modeli inceler. `rechecked-r<n>.json`, kesitler, `REVIEW_R<tur>.md` ve `reverse` için `DEVIATION_R<n>.md` yazar. |
| `measure` | [verifier](verifier.md) | Hazır modelde istenen ölçüleri `VERIFY_R<n>.md` dosyasında bildirir. |
| `dfm` | [dfm-reviewer](dfm-reviewer.md) | Seçilen işlem için kartları ve ölçüleri `DFM_REVIEW.md` içinde karşılaştırır. |
| `step` | [step-exchange](../skills/step-exchange/SKILL.md) uygulayan ajan | STEP'i kaydeder, geri alıp ölçer ve `EXCHANGE_R<n>.md` yazar. |
| `drawing` | [drafter](drafter.md) | Onaylı modelden PDF ve `DRAWING_CHECK.md` üretir. |
| `views` | [renderer](renderer.md) | İstenen PNG dosyalarını üretir ve `VIEWS.md` içinde listeler. |
| `render`, `animation` | [renderer](renderer.md) | Ürün PNG'si veya MP4 ile birlikte sahneyi ve kaynak özetini hazırlar. |
| `output-review` | [output-reviewer](output-reviewer.md) | Her teslim dosyasını açıp bağımsız kontrol eder. `OUTPUT_REVIEW_R<n>.md` yazar. |

## Oturum sınırları

- Aynı revizyonu modelleyen, doğrulayan ve bağımsız inceleyen farklı oturumlarda çalışır.
  Tasarım inceleyicisi şartnameyi veya kaynak analizini de hazırlamamış olmalıdır.
- İnceleyiciyi temiz bağlamla başlat. Özgün talebi, kaynakları, ölçütleri ve değiştirilmeyecek modeli ver.
  İlk ölçümünü kaydettikten sonra önceki sonuçları, modeli kuranın açıklamasını ve bulguları açsın.
- Dosya üreticisi kendi çıktısını onaylayamaz. Alt ajan desteği yoksa bağımsız bir insan veya ayrı
  inceleme oturumu gerekir. Bu gerçekleşene kadar sonucu taslak olarak bildir.
- CAD oturumunu paylaşan ajanları sırayla çalıştır. Kalıcı belgeyi değiştirecek deneyler ayrı kopyada yapılır.

## Rol tanımları

Her Markdown dosyası bir rol tanımlar. Başlıktaki alanlar `name`, İngilizce `description` ve `status` ile
sınırlıdır. Gövde bölümleri Görev, Girdi, Çıktı, Kullandığı skill'ler, Devir ve Yapmaz şeklindedir.
Dosya yollarını depo kökünden ters tırnak içinde ver. `tools/sync.py` kaynakları Claude Code, Codex ve
Antigravity için üretir. Ajanı çağırma sorumluluğu kullanılan uygulamadaki koordinatöre aittir.
