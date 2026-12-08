# cad-fusion360 · araç başvurusu (93 araç)

> Kaynak: fusion360-mcp-server README "Available Tools (93)", commit `19b9f1e`, 8 Aralık 2026'da okundu.
> Lisans: MIT, Copyright (c) 2025 Faust Network, Inc. Açıklamalar README'den olduğu gibi (İngilizce) alındı;
> uzun tireler ":" ile değiştirildi. İlk parça için gereken araçların parametreleri en altta
> (kaynak: `src/fusion360_mcp/tools.py`). Bu liste bu makinede Fusion'a karşı denenmedi.

Bütün uzunluklar cm, açılar derece (kaynak: README "Notes", `tools.py`).

> Tools marked **(2026+)** require a recent Fusion build : they use APIs introduced in the January to July 2026 releases and are live-tested on Fusion 2705 (arm64).

### Scene & Query
| Tool | Description |
|------|-------------|
| `ping` | Health check (instant, no Fusion API) |
| `get_scene_info` | Design name, bodies, sketches, features, camera |
| `get_object_info` | Detailed info about a named body or sketch |
| `get_bounding_box` | Axis-aligned bbox (min/max/size/center) for body or component; unions all bodies when called on a component |
| `list_components` | List all components in the design |

### Design Type Safety
| Tool | Description |
|------|-------------|
| `get_design_type` | Check if design is in parametric or direct mode |
| `set_design_type` | Switch design type (parametric/direct recovery) |

### Sketching
| Tool | Description |
|------|-------------|
| `create_sketch` | New sketch on xy/yz/xz plane, optional offset |
| `draw_rectangle` | Rectangle in most recent sketch |
| `draw_circle` | Circle in most recent sketch |
| `draw_line` | Line in most recent sketch |
| `draw_arc` | Arc (center + start + sweep angle) |
| `draw_spline` | Fit-point or control-point spline |
| `create_polygon` | Regular polygon (3 to 64 sides) |
| `add_constraint` | Geometric constraint (coincident, parallel, tangent, etc.) |
| `auto_constrain` | **(2026+)** Auto-constrain a sketch via the AutoConstrain API : 3 result options (thorough / fast / tolerance-adjusting) |
| `add_dimension` | Driving dimension (distance, angle, radial, diameter) |
| `offset_curve` | Offset connected sketch curves |
| `trim_curve` | Trim at intersections |
| `extend_curve` | Extend to nearest intersection |
| `project_geometry` | Project edges/bodies onto sketch plane |

### Features
| Tool | Description |
|------|-------------|
| `extrude` | Extrude a sketch profile |
| `revolve` | Revolve a profile around an axis |
| `sweep` | Sweep a profile along a path |
| `loft` | Loft between two or more profiles |
| `fillet` | Round edges (all/top/bottom/vertical) |
| `chamfer` | Chamfer edges |
| `shell` | Hollow out a body |
| `mirror` | Mirror a body across a plane |
| `create_hole` | Hole feature on a body face |
| `rectangular_pattern` | Pattern in rows and columns |
| `circular_pattern` | Pattern around an axis |
| `create_thread` | Add threads (cosmetic or modeled) |
| `draft_faces` | Draft/taper faces for mold release |
| `split_body` | Split a body using a plane |
| `split_face` | Split faces of a body |
| `offset_faces` | Push/pull faces by a distance |
| `scale_body` | Scale uniformly or non-uniformly |
| `suppress_feature` | Suppress a timeline feature |
| `unsuppress_feature` | Re-enable a suppressed feature |

### Body Operations
| Tool | Description |
|------|-------------|
| `move_body` | Translate a body by (x, y, z) |
| `rename_body` | Rename a body (searches root and all components) |
| `boolean_operation` | Join/cut/intersect two bodies |
| `delete_all` | Clear the design |
| `undo` | Undo last operation (with design-type safety guard) |

### Direct Primitives
| Tool | Description |
|------|-------------|
| `create_box` | Box (via TemporaryBRepManager, history-less) |
| `create_box_parametric` | History-based box: sketch rectangle + dimensions + extrude. `length`/`width`/`height` accept numbers (cm) or string expressions referencing User Parameters (e.g. `"boxL"`, `"outer - 2*wall_t"`) |
| `create_cylinder` | Cylinder |
| `create_sphere` | Sphere |
| `create_torus` | Torus |

### Surface Operations
| Tool | Description |
|------|-------------|
| `patch_surface` | Create a patch surface from boundary edges |
| `stitch_surfaces` | Stitch surface bodies into one |
| `thicken_surface` | Thicken a surface into a solid |
| `ruled_surface` | Ruled surface from an edge |
| `trim_surface` | Trim a surface with another body |

### Sheet Metal
| Tool | Description |
|------|-------------|
| `create_flange` | Create a flange on an edge |
| `create_bend` | Add a bend |
| `flat_pattern` | Create flat pattern |
| `unfold` | Unfold specific bends |

### Construction Geometry
| Tool | Description |
|------|-------------|
| `create_construction_plane` | Offset, angle, midplane, 3-point, tangent |
| `create_construction_axis` | Two-point, intersection, edge, perpendicular |
| `create_ucs` | **(2026+, preview API)** User Coordinate System at a point with optional rotation |

### Assembly
| Tool | Description |
|------|-------------|
| `create_component` | Create a sub-assembly component |
| `add_joint` | Joint between two components |
| `create_as_built_joint` | Joint from current positions |
| `create_rigid_group` | Lock components together |

### Inspection & Analysis
| Tool | Description |
|------|-------------|
| `measure_distance` | Minimum distance between entities |
| `measure_angle` | Angle between entities |
| `get_physical_properties` | Mass, volume, area, center of mass |
| `create_section_analysis` | Section plane through model |
| `check_interference` | Detect collisions between components |
| `compare_meshes` | **(2026+)** Deviation statistics between two mesh bodies (min/max/mean/RMS, cm) : e.g. validate against a reference STL |

### Appearance
| Tool | Description |
|------|-------------|
| `set_appearance` | Assign material appearance from library |
| `set_color` | **(2026+)** Assign a flat RGB color (+ opacity) to a body |

### Parameters
| Tool | Description |
|------|-------------|
| `get_parameters` | List all user parameters |
| `create_parameter` | Create a new parameter |
| `set_parameter` | Update a parameter value |
| `delete_parameter` | Remove a parameter |

### Import / Export
| Tool | Description |
|------|-------------|
| `import_mesh` | Import STL/OBJ/3MF as mesh body via `MeshBodies.add()`. Unit-aware (`mm`/`cm`/`m`/`in`/`ft`). Returns the mesh name and bounding box |
| `export_stl` | Export body as STL (supports bodies inside components) |
| `export_step` | Export body as STEP (supports bodies inside components) |
| `export_f3d` | Export design as Fusion archive |
| `export_view_sheet` | Export multi-view PNG sheet (iso/front/top/right) for visual inspection |
| `export` | Unified dispatcher : routes to `export_stl`/`export_step`/`export_f3d` based on explicit `format` or file-extension inference |

### CAM / Manufacturing
| Tool | Description |
|------|-------------|
| `cam_create_setup` | Create a manufacturing setup (milling/turning/cutting); applies stock mode/offsets |
| `cam_create_operation` | Add a machining operation (face, contour, adaptive, drilling, etc.); applies stepdown/feed/speed/coolant parameters |
| `cam_generate_toolpath` | Generate toolpaths for operations |
| `cam_post_process` | Post-process to G-code : pass a full `.cps` path (cloud-post builds don't ship local posts) |
| `cam_list_setups` | List all manufacturing setups |
| `cam_list_operations` | List operations in a setup |
| `cam_get_operation_info` | Get operation details (strategy, tool, parameters) |

### Code Execution
| Tool | Description |
|------|-------------|
| `execute_code` | Run arbitrary Python in Fusion (REPL-style) |

### Perception
| Tool | Description |
|------|-------------|
| `render_view` | Capture the active viewport as PNG (optional camera preset: iso/front/top/...). Returns an image block for visual verification |

## İlk parça için parametreler

Kaynak: `src/fusion360_mcp/tools.py` (JSON şemaları) ve `addon/server/command_handler.py` (davranış).
Zorunlu parametreler kalın.

| Araç | Parametreler | Not |
|---|---|---|
| `ping` | yok | yanıt `{"ok": true, "status": "pong"}` (README), Fusion API'ye dokunmaz |
| `get_scene_info` | yok | gövde listesi `volume`, `area` ile; eskizlerde `profile_count` |
| `get_design_type` | yok | `parametric` ya da `direct` |
| `set_design_type` | **`design_type`** (`parametric`, `direct`) | direct moddan kurtarmak için `parametric` |
| `create_sketch` | `plane` (`xy`, `yz`, `xz`, varsayılan `xy`), `z_offset` (cm) | |
| `draw_rectangle` | **`width`**, **`height`**, `origin_x`, `origin_y`, `origin_z` | `origin` bir köşe, karşı köşe `origin + (width, height)` |
| `draw_circle` | **`radius`**, `center_x`, `center_y`, `center_z` | yarıçap, çap değil |
| `draw_line` | **`start_x`**, **`start_y`**, **`end_x`**, **`end_y`**, `start_z`, `end_z` | |
| `extrude` | **`height`**, `profile_index` (0), `operation` (`new_body`, `join`, `cut`, `intersect`), `direction` (`positive`, `negative`, `symmetric`) | en son eskizin profilini kullanır |
| `create_hole` | **`diameter`**, **`depth`**, `body_name`, `body_index`, `face_selection` (`top`, `bottom`), `center_x`, `center_y` | çap; merkez model koordinatı; yalnız verilen gövdeyi keser |
| `fillet` | **`radius`**, `body_name`, `body_index`, `edge_selection` (`all`, `top`, `bottom`, `vertical`) | |
| `rename_body` | **`body_name`**, **`new_name`** | kök ve bileşenlerde arar |
| `create_box_parametric` | **`length`**, **`width`**, **`height`** (sayı cm ya da ifade), `origin_x/y/z`, `plane`, `component_name`, `body_name` | geçmişli kutu |
| `create_parameter` | **`name`**, **`value`**, **`unit`**, `comment` | `value` verilen `unit` ile |
| `get_bounding_box` | **`name`** (gövde ya da bileşen) | `min`, `max`, `size`, `center` cm |
| `get_object_info` | **`name`** | gövdede yüz / kenar / köşe sayısı ve bbox |
| `get_physical_properties` | **`body_name`**, `accuracy` (`low`, `medium`, `high`, `very_high`) | kütle, hacim, alan, yoğunluk, kütle merkezi |
| `measure_distance` | **`entity_one`**, **`entity_two`** (ad ya da `'x,y,z'`) | en kısa mesafe |
| `export_step` | **`body_name`**, `file_path` | varsayılan `~/Desktop/<ad>.step` |
| `export_stl` | **`body_name`**, `file_path` | varsayılan `~/Desktop/<ad>.stl` |
| `export` | `format` (`stl`, `step`, `stp`, `f3d`), `body_name`, `file_path` | biçim uzantıdan da çıkarılır |
| `render_view` | `view` (`current`, `iso`, `front`, `back`, `top`, `bottom`, `left`, `right`), `width`, `height`, `fit` | PNG döner, büyüktür |
| `execute_code` | **`code`** | hazır adlar: `app`, `ui`, `design`, `component`, `adsk`, `math`; son ifadenin değeri döner |

## MCP kaynakları ve istemleri

README "MCP Protocol Features": kaynaklar `fusion360://status`, `fusion360://design`, `fusion360://parameters`;
şablonlar `fusion360://body/{name}`, `fusion360://component/{name}`; istemler `create-box`,
`model-threaded-bolt`, `sheet-metal-enclosure`. Her araç `readOnlyHint`, `destructiveHint`, `idempotentHint`
ile etiketli. `--mode mock` Fusion olmadan sahte veri döner.
