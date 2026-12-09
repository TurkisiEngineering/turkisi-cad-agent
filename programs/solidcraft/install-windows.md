# SolidCraft · Windows kurulumu

> Durum: draft. Kurulumun kendisi bu makinede yapılmadı (SolidCraft 0.53.0 önceden kuruluydu); kurulum adımları
> kaynaktan, kurulumdan sonraki kontroller bu makinede denendi (8 Aralık 2026).

Amaç: SolidCraft ve bağlantısını Windows'ta adım adım kurmak.

Her komutun yanında bir işaret var: "bu makinede denendi (8 Aralık 2026)" ya da "kaynak: ..., bu makinede denenmedi".

## Gerekenler

- Windows 10 ya da 11, x64 (ARM64 ve 32 bit için ayrı MSI var; kaynak: `docs/downloads.md`).
- Ajan aracı: Claude Code, Codex ya da Antigravity.
- Python 3: yalnız bu hub'ın araçları ve `skills/cad-solidcraft/scripts/mcp_smoke.py` için (standart kütüphane yeter).
- Yönetici hakkı: gerekmez, kullanıcı bazlı kurulum seçilirse. Sessiz kurulumda (`/qn`) MSI varsayılan olarak
  bütün kullanıcılar için kurmaya çalışır ve yönetici hakkı olmadan `Error 1925` ile düşer (çıkış kodu 1603).
  Kullanıcı bazlı sessiz kurulum yönetici hakkı istemeden geçer (bu makinede denendi, 9 Aralık 2026, SolidCraft 0.59.0):

  ```powershell
  msiexec /i solidcraft-windows-x64.msi /qn ALLUSERS=2 MSIINSTALLPERUSER=1
  ```

  Program `%LOCALAPPDATA%\Programs\SolidCraft\` altına kurulur ve bu klasör kullanıcı `PATH`'ine eklenir.

## Kurulum adımları

1. MSI'ı indir: <https://github.com/tangency-labs/solidcraft/releases/latest/download/solidcraft-windows-x64.msi>
   (kaynak: SolidCraft README, bu makinede denenmedi). Kurmadan çalışan taşınabilir zip de var:
   `solidcraft-windows-x64-portable.zip` (kaynak: `docs/downloads.md`, bu makinede denenmedi).
2. MSI'ı çalıştır. Windows dosyaları henüz imzasız; SmartScreen uyarırsa **More info**, sonra **Run anyway**
   (kaynak: README, bu makinede denenmedi).
3. Kurulum klasörü: kaynağa göre varsayılan `C:\Program Files\SolidCraft` (`solidcraft.exe` ve `solidcraft-cli.exe`
   yan yana). Bu makinede ise program `%LOCALAPPDATA%\Programs\SolidCraft\` altında ve bu klasör kullanıcı `PATH`'inde.
   Hangisini göreceğin kurulum biçimine bağlı; aşağıdaki `where.exe` komutu gerçek yeri söyler.
4. Yeni bir terminal aç (PATH yenilensin), sonra "Kurulumu doğrula" adımına geç.

Eski sürüm uyarısı (kaynak: README): SolidCraft 0.53 ya da daha eskisi kuruluysa uygulama içi güncelleme 0.58'e
geçemez; MSI'ı ya da taşınabilir zip'i bir kez elle indir. 0.54 ve sonrası uygulama içinden güncellenir.

## MCP ya da Python bağlantısı

Bağlantı yolu MCP'dir; ayrı bir paket kurulmaz, sunucu `solidcraft-cli.exe` içindedir.

- Bu hub'da: `programs/solidcraft/mcp.json` `"status": "active"` olduğu için `python tools/sync.py` Claude Code
  (`.mcp.json`), Codex (`.codex/config.toml`) ve Antigravity (`.agents/mcp_config.json`) dosyalarını yazar.
  Elle yazılacak parçalar: [smoke-test.md](smoke-test.md), adım 2.
- `uv` kuruluysa kurulumsuz yol: `uvx solidcraft mcp` (PyPI'daki `solidcraft` paketi `solidcraft-cli`'yi taşır;
  kaynak: `docs/mcp.md`, bu makinede denenmedi).
- SolidCraft uygulaması açıldığında kendisi de bulduğu AI istemcilerine (`~/.claude.json`, `~/.codex/config.toml`
  ...) `solidcraft` adlı bir sunucu ekler (kaynak: `docs/mcp.md`). Bu makinede `solidcraft-cli mcp setup --dry-run`
  bu girdilerin zaten yazılmış olduğunu gösterdi. Ayar: **Settings › Assistant › Make SolidCraft available to AI
  apps on this computer**. Aynı adla hub'ın `.mcp.json` girdisi de olur; bkz. [known-traps.md](known-traps.md).

## Kurulumu doğrula

```powershell
where.exe solidcraft-cli
solidcraft-cli --version
```

Bu makinede denendi (8 Aralık 2026). Çıktı (`where.exe` tam yolu açık yazar; burada kısaltıldı):

```
%LOCALAPPDATA%\Programs\SolidCraft\solidcraft-cli.exe
solidcraft-cli 0.53.0
```

Senin sürüm numaran daha yeni olabilir. Sonra MCP sunucusunu dene (hub kökünde):

```powershell
python skills/cad-solidcraft/scripts/mcp_smoke.py
```

Bu makinede denendi (8 Aralık 2026), son satır `PASS`. Ayrıntı: [smoke-test.md](smoke-test.md).

## Sık karşılaşılan sorunlar

| Belirti | Neden | Çözüm |
|---|---|---|
| `'solidcraft-cli' is not recognized` | eski Windows kurulumları klasörü `PATH`'e eklemez (kaynak: README) ya da terminal kurulumdan önce açıldı | yeni terminal aç; olmazsa tam yolu kullan: `"C:\Program Files\SolidCraft\solidcraft-cli.exe"` ya da `"%LOCALAPPDATA%\Programs\SolidCraft\solidcraft-cli.exe"`. JSON içinde ters bölüler ikilenir |
| SmartScreen kurulumu durdurdu | dosyalar imzasız | **More info**, **Run anyway** |
| Uygulama içi güncelleme bitmiyor | 0.53 ve öncesi | MSI'ı elle indir (yukarıda) |
| `mcp_smoke.py` `FAIL: 'solidcraft-cli' not found` | PATH | `python skills/cad-solidcraft/scripts/mcp_smoke.py --cli "<tam yol>"` |
