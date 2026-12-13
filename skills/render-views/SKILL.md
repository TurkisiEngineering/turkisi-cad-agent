---
name: render-views
description: Produces a fixed set of standard views (front, top, right, isometric) and section images of a CAD model as PNG files with consistent names, framing and view directions, and lists them in VIEWS.md. Images support review and presentation but never prove a dimension. Use when the user asks for görsel, render, görünüş, kesit görüntüsü, ekran görüntüsü, standard views or images for a review.
status: draft
---

# render-views

Amaç: Bir modelin her seferinde aynı yönlerden, aynı adlarla, kırpılmadan görüntülerini üretmek; inceleyenin ve
kullanıcının modeli aynı şekilde görmesini sağlamak.

## Ne zaman kullanılır

- `design-review` görsel istediğinde (izometrik ve kesitler).
- Kullanıcı görsel, render, ekran görüntüsü istediğinde.
- Teslimde (onaylanmış revizyonun sunum görselleri).

`shared/workflow.md` uyarınca yalnız mevcut modelin görselleri istenirse `existing` rotasında
geometriyi değiştirmeden çalış. Yeni veya değiştirilmiş modelde teslim görselleri için önce güncel
doğrulama ve bağımsız tasarım onayı gerekir. İnceleme sırasında gereken kesitler ara çıktıdır.

## Girdi

- Model ve revizyonu `r<n>`.
- İstenen set: `inceleme` (varsayılan) ya da `sunum`.
- Kesit gerekiyorsa kesit düzlemleri (şartnamedeki kritik özelliklerden geçen).
- Programın görsel üretme yolu: `skills/cad-<program>/SKILL.md`. Eksenler: `shared/units-and-axes.md`.

## Standart set

Bakış yönleri `shared/units-and-axes.md` ile aynıdır (Z yukarı, ön görünüşte göz -Y tarafında).

| Görünüş | Dosya adı | Bakış | inceleme | sunum |
|---|---|---|---|---|
| ön | `views/<parca-adi>-r<n>-on.png` | +Y yönüne | evet | isteğe bağlı |
| üst | `views/<parca-adi>-r<n>-ust.png` | -Z yönüne | evet | isteğe bağlı |
| sağ | `views/<parca-adi>-r<n>-sag.png` | -X yönüne | evet | isteğe bağlı |
| izometrik | `views/<parca-adi>-r<n>-izo.png` | (+X, -Y, +Z) köşesinden | evet | evet |
| kesit | `views/<parca-adi>-r<n>-kesit-<eksen><değer>.png` | kesit düzlemine dik | gerekirse | hayır |

Kesit adı örneği: `kesit-y0` (Y=0 düzlemi), `kesit-x12.5`. Kesit düzlemi şartnamedeki bir özellikten
geçiyorsa `VIEWS.md` içinde o D satırının kimliği yazılır.

## Adımlar

1. **Programın yolunu oku.** Programın skill'i görsel üretmeyi nasıl yapıyor (MCP aracı, betik, programın
   kendi dışa aktarımı). Program görsel üretemiyorsa bunu söyle ve görseli STL'den başka bir araçla üretmeyi
   öner; o zaman `VIEWS.md` içine "STL'den üretildi" yaz.
2. **Görünüş ayarı.** Her görünüşte:
   - bakış yönü tablodaki gibi; perspektif yerine ortografik (izometrik dahil), program izin veriyorsa,
   - model çerçeveye sığar ve hiçbir kenarı kırpılmaz; her yanda boşluk kalır,
   - aynı setteki görüntüler aynı çözünürlükte.
   Çözünürlük ve renk için kaynaklı bir standart bu depoda yok; programın varsayılanı kullanılır ve `VIEWS.md`
   içinde yazılır.
3. **Kesitler.** Kesit düzlemini sayıyla ve eksenle belirle. Kesitte kesilen yüzler kesilmeyenlerden ayırt
   edilebilir olmalı (program destekliyorsa farklı renk ya da tarama).
4. **Kaydet.** Dosyaları `out/<parca-adi>/views/` altına tablodaki adlarla kaydet. Eski revizyonların görselleri
   silinmez. Tasarım incelemesinde kayda alınmış görsel aynıysa olduğu gibi kullan.
   Kadraj, stil veya çözünürlük değişecekse ayrı dosya adı kullan (ör. `-izo-sunum.png`).
   `VIEWS.md` içine yalnız teslim edilecek güncel PNG dosyalarını yaz.
5. **Kontrol et.** Her dosyayı aç ve bak: boş mu, model görünüyor mu, kırpılmış mı, yön doğru mu (ön görünüşte Z
   yukarı mı). Yanlışsa yeniden üret.
6. **Listele.** `out/<parca-adi>/VIEWS.md`: rapor başlığı ve tablo:

```
| dosya | görünüş | bakış yönü | kesit düzlemi | ilgili satır | not |
|---|---|---|---|---|---|
| views/montaj-braketi-r2-izo.png | izometrik | (+X,-Y,+Z) | | | ortografik |
| views/montaj-braketi-r2-kesit-y0.png | kesit | +Y | Y=0 | D6 et kalınlığı | |
```

## Doğrulama

- [ ] İstenen setin bütün dosyaları var ve açılıyor.
- [ ] Hiçbir görüntüde model kırpılmamış.
- [ ] Bakış yönleri tabloyla aynı; ön görünüşte Z yukarı.
- [ ] Dosya adlarında revizyon var ve modelin revizyonuyla aynı.
- [ ] `VIEWS.md` yazıldı.

Ara görselleri isteyen inceleyiciye ilet. Kullanıcıya verilecek PNG'leri ve `VIEWS.md` dosyasını
bağımsız `output-reviewer` incelemesine bırak. İnceleyici her dosyayı açıp yön, kadraj, kesit ve
revizyonu kontrol eder. Hatalı görseli yenileyip tekrar incelet. Model değişirse önce `verifier`
ve bağımsız `design-reviewer` kontrollerini yenile.

## Tuzaklar

- Görsele bakıp ölçü söylemek. Görsel bir şeyin yanlış olduğunu gösterir, doğru olduğunu kanıtlamaz
  (`shared/measure-before-claim.md`).
- Programın varsayılan kamerasını kullanıp yönleri karıştırmak (bazı programlarda yukarı eksen Y'dir).
- Kenarların, etiketlerin ya da ölçü yazılarının çerçeveden taşması.
- Eski revizyonun görselini yeni revizyon adıyla kaydetmek: model güncellendikten sonra üret.
- Müşteriye ait ya da yayınlanmamış bir parçanın görselini izinsiz paylaşmak.

## İlgili bilgi kartları

Bu skill kart gerektirmez.
