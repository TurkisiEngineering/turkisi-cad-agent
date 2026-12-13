# Delik kaydığında hangi kontrol yakalar?

Bu isteğe bağlı test `cad-build123d` ile iki katı oluşturur ve gerçek ölçümlerini `cad-verify` ile
aynı şartnameye göre karşılaştırır. Geometri bellekte kalır. Test bir CAD oturumu açmaz ve dosya üretmez.

## Çalıştırma

Depo kökünde, build123d kurulu bir Python ortamında çalıştırın.

```sh
python -B tests/cad-build123d/check_shifted_hole.py
```

## İstem ve beklenen sonuç

Merkezi orijinde olan 40 × 30 × 10 mm blokta Z boyunca merkezden geçen Ø8 mm bir delik açın.
İkinci modelde yalnız deliği +X yönünde 1 mm kaydırın. Şartname her iki durumda aynı kalsın.

Her iki model için beklenen hacim `40 × 30 × 10 - π × 4² × 10 ≈ 11497.3452 mm³`.
Deliğin dış kenarlara değmemesi nedeniyle sınırlar X için -20..20, Y için -15..15 ve Z için
-5..5 mm kalır. Testte hacim toleransı ±0.001 mm³, sınır toleransı ±0.001 mm, çap toleransı
±0.05 mm ve eksen konumu toleransı ±0.10 mm olarak belirlenmiştir.

## Kabul ölçütü

Betik delik çapını ve eksenini kesimden sonra silindirik yüzden okur. Her iki parçada da tek geçerli
katı, hacim, sınırlar, çap ve Y konumu kontrolü geçmelidir. İlk modelde dokuz satırın tamamı
`GEÇTİ`, ikinci modelde yalnız D2 (eksen X) `KALDI` olmalıdır. Başka sonuçta betik hata verir.
Son satırdaki `PASS` regresyon testinin başarılı olduğunu bildirir.

## Deneme kaydı

14 Aralık 2026 tarihinde Windows ve build123d 0.14.0 ile iki katıda da 11497.34517543 mm³ ölçüldü.
X eksen konumları sırasıyla 0.000 ve 1.000 mm çıktı. Yalnız ikinci modelin D2 satırı kaldı.
