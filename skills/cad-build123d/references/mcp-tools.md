# build123d-mcp araçları

Bu liste 8 Aralık 2026'da Windows 11'de `uv tool run --python 3.12 build123d-mcp@latest` stdio üzerinden başlatılıp
`initialize` ve `tools/list` gönderilerek alındı. Sunucu: `build123d-mcp 0.3.91`, protokol `2025-06-18`.
`version` aracının çıktısı: build123d 0.13.0, build123d-drafting-helpers 0.15.5, bd_warehouse 0.4.0, augura 0.1.8.

Açıklamalar kaynak: build123d-mcp `llms.md` ve `server.py`. "denendi" yazanlar bu makinede çağrıldı.

## 48 araç, gruplu

| Grup | Araçlar |
|---|---|
| Oturum ve kod | `execute` (denendi), `execute_file`, `script`, `reset`, `session_state`, `destroy_session`, `list_sessions`, `version` (denendi), `health_check` (denendi), `workflow_hints` |
| Ölçüm ve doğrulama | `measure` (denendi), `validate` (denendi), `locate_gate_defects`, `design_audit`, `cross_sections`, `analyze_printability`, `compare` |
| Özellik tanıma | `find_holes`, `find_hole_patterns`, `find_bosses`, `find_bored_bosses`, `find_countersinks`, `recognise_features`, `find_candidates`, `interface_features`, `inspect_part`, `resolve` |
| Düzenleme | `edit_feature`, `bank_candidate` |
| Görüntü | `render_view` |
| Dosya | `export` (denendi), `import_cad_file`, `mesh_section`, `mesh_holes` |
| Anlık görüntü | `save_snapshot`, `restore_snapshot` |
| Hata | `last_error`, `repair_hints`, `repair_advice` |
| Teknik resim | `inspect_drawing`, `prepare_drawing`, `crop_drawing`, `view_axes`, `lint_drawing`, `render_drawing`, `save_drawing_annotations`, `suggest_view_layout` |
| Skill | `install_skill` (bu hub'da çağrılmaz, aşağıya bak) |

Not: `llms.md` bazı araçları (`clearance`, `interference`, `inspect_features`, `diff_step`, `diff_snapshot`,
`search_library`, `load_part`) ayrı başlıkla anlatıyor; bunlar 0.3.91'in `tools/list` yanıtında yoktu. `llms.md`
analiz fonksiyonlarının (`measure`, `clearance`, `find_holes` ...) `execute` içinde de çağrılabildiğini söylüyor.
`search_library` ve `load_part` sunucu `--library` ile başlatılmazsa çalışmaz (kaynak: `llms.md`).
`suggest_spec` ve `verify_spec` yalnız `--experimental` ile açılır (kaynak: `llms.md`).

## Kaynaklar (resources/list)

`build123d://quickref`, `build123d://selectors`, `build123d://drafting`, `build123d://drafting-api`,
`build123d://presentation`, `build123d://session`, `build123d://bd_warehouse`, `build123d://skill/drawing`,
`build123d://skill/modeling`, `build123d://skill/edit`, `build123d://skill/repair`.

Kod yazmadan önce `build123d://quickref` okunur: sürüme uygun API sözdizimi orada (kaynak: `llms.md`).

## Duman testinde görülen yanıtlar

`execute` (kod: `from build123d import *`, `part = Box(40, 30, 10) - Cylinder(4, 10)`, `show(part, 'part')`):
`Registered 'part': volume=1.15e+04 ..., faces=7`.

`measure(object_name="part")`: `"volume": 11497.3452`, `"area": 3950.7964`, topoloji 7 yüz, 15 kenar, 10 köşe,
bbox `xsize 40.0`, `ysize 30.0`, `zsize 10.0`, merkez (0, 0, 0), yüzey envanterinde `"type": "Cylinder", "diameter": 8.0`.

`validate(object_name="part")`: `Validity gate: PASS`, `"n_solids": 1`, `"watertight_manifold": true`,
`"brep_valid": true`, `"reasons": []`.

`export(filename="out/mcp_block.step", format="step", object_name="part")`: dosya sunucunun çalışma klasörünün
altına yazıldı, yanıt tam yolu ve hacim, kutu, yüz sayısını verdi.

`health_check`: `render_png`, `render_svg`, `export_step`, `export_stl` hepsi `"ok": true`.

## install_skill

Parametreler (`tools/list` şeması): `target` (varsayılan `"claude"`), `skill` (varsayılan `"modeling"`), `force`
(varsayılan `false`). `server.py` açıklamasına göre hedefler: `claude` → `.claude/skills/<skill-dir>/SKILL.md`,
`agents-md` → `AGENTS.md`, `cursor` → `.cursor/rules/<skill-dir>.mdc`, `windsurf` → `.windsurfrules`.
Bu hub'da `AGENTS.md` elle yazılan tek kaynak, `.claude/` üretilen klasör: bu yüzden çağrılmaz; skill MCP kaynağı
olarak okunur.

## Güvenlik ve sınırlar (kaynak: `llms.md`, `README.md`)

- `execute` sandbox: yalnız izinli modüller (`build123d`, `bd_warehouse`, `math`, `numpy`, güvenli stdlib ...);
  `open`, `eval`, `exec` kaldırılmış; `os`, `pathlib`, `subprocess`, ağ engelli. Süre sınırı varsayılan 120 s.
- HTTP modu kimlik doğrulamasız; bu hub stdio kullanır. HTTP gerekirse yalnız localhost.
