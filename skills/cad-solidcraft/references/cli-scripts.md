# cad-solidcraft · MCP araçları ve komut betikleri

> Durum: draft. "denendi" satırları bu makinede SolidCraft 0.53.0 ile çalıştırıldı (8 Aralık 2026); diğerleri
> kaynak: `docs/mcp.md`, `solidcraft-cli --help`, `skills/solidcraft-modeling/reference.md`.

## MCP sunucusu

```
solidcraft-cli mcp              # otomatik: uygulama açıksa ona bağlanır, değilse başsız (denendi: başsız açtı)
solidcraft-cli mcp --headless   # her zaman başsız (denendi)
solidcraft-cli mcp --connect 127.0.0.1:7878   # belirli uygulama penceresine (kaynak, denenmedi)
solidcraft-cli mcp --allow-path DIR           # bu klasöre kaydet / dışa aktar izni (kaynak, denenmedi)
solidcraft-cli mcp --compact    # kısa çıktı (kaynak, denenmedi)
solidcraft-cli mcp --all-tools  # bütün araçları listele (kaynak, denenmedi)
```

El sıkışma (denendi): `initialize` → `serverInfo {"name":"solidcraft","version":"0.53.0"}`, protokol `2025-06-18`;
`tools/list` → `find_commands, call_command, batch, inspect_design, measure, body_topology, pending, skill_reference`.
Listede olmayan araçlar (`version`, `save`, `export`, `screenshot`, `execute`, `list_commands`) adla çağrılınca
cevap verir (kaynak; `version` denendi: `{"commit":"3e72c48...","mode":"headless","version":"0.53.0"}`).

## Çekirdek araçlar, kısa

| Araç | Örnek | Not |
|---|---|---|
| `find_commands` | `{"query":"hole","limit":3}` | denendi: `solid.hole`, `inspect.hole_stacks`, `drawing.hole_callout` |
| `call_command` | `{"id":"solid.box","params":{...}}` | şemaya göre önce kontrol eder; denendi: `` `height` is required `` |
| `batch` | `{"commands":[...],"verbose":false}` | ya hep ya hiç; denendi: hata `failed.index`, `rolled_back: true` |
| `measure` | `{"summary":true}` | denendi |
| `body_topology` | `{"body":"Block","faces":"cylinders"}` | denendi |
| `inspect_design` | `{"measure":false,"sketches":false}` | denendi |
| `skill_reference` | `{"skill":"solidcraft-modeling","file":"SKILL.md"}` | denendi |
| `pending` | | `still running:` hatasından sonra sonucu bekler (kaynak) |

## Komut betiği

Betik bir batch'in biçimidir: `{"commands":[{"command":ID,"params":{...}}, ...]}`. Örnek:
`programs/solidcraft/examples/block-with-hole.json`.

```
solidcraft-cli eval betik.json                              # kur ve ölç, dosya yazma (denendi)
solidcraft-cli run betik.json --out parca.step --save parca.sc   # kur, yaz (denendi)
solidcraft-cli eval parca.sc --param D=10                   # kayıtlı tasarım başka değerde (denendi)
solidcraft-cli snapshot betik.json --out a.png --view iso   # PNG (denendi)
solidcraft-cli commands solid.box                           # komut özeti (denendi)
solidcraft-cli commands --id solid.hole                     # tek komutun belgesi ve şeması (denendi)
```

- Hata veren adım çalışmayı durdurur ve kendini adlandırır, hiçbir dosya yazılmaz. Denendi:
  ``error: step 6 (solid.hole): invalid parameters for `solid.hole`: `position` [0, 0, 12] is not on a face of a body``,
  çıkış kodu 1.
- `eval` çıktısı `measure` ile aynı alanları verir: `volume_mm3`, `area_mm2`, `bbox`, `faces`, `center_of_mass`.
- Gövde adı `body_name` ile; yoksa `Body1`, `Body2`.
- PowerShell'de `>` ile JSON'u dosyaya yönlendirme BOM ekleyebilir; `--json-out FILE` kullan (kaynak: `--help`).

## Hangisi ne zaman

- Ajan sohbette parça kuruyorsa: MCP (`batch` + `measure`).
- Tasarım depoya girecek, tekrar üretilecek ya da paralel çalışılacaksa: betik + `solidcraft-cli`
  (kaynak: checking skill; MCP oturumu tektir ve paylaşılır).
