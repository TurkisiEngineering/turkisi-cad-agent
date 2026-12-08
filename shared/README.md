# shared

Bütün skill'lerin ve ajanların ortak kullandığı kurallar. Skill'ler bu dosyalara depo kökünden yol ile işaret
eder (ör. `shared/measure-before-claim.md`); kural bir kez burada yazılır, skill'lerde tekrar edilmez.

## Dosyalar

- [units-and-axes.md](units-and-axes.md): birimler (mm, derece), sağ el, Z yukarı, orijin, programa özel istisnalar
- [measure-before-claim.md](measure-before-claim.md): ölçmeden konuşmayız; izin verilen ve yasak cümleler
- [output-format.md](output-format.md): iş klasörü, rapor başlığı, ölçüm tablosu, inceleme kararı, dosya adları
- [naming.md](naming.md): dosya, parça, özellik, parametre adları ve kimlikler
- [security.md](security.md): localhost MCP, anahtarlar, kod çalıştıran araçlar, dış içerik

## Öncelik

Bir program farklı çalışıyorsa (birim, eksen, ad kısıtı) `programs/<program>/conventions.md` geçerlidir;
raporlanan değerler yine bu klasördeki biçime çevrilir.
