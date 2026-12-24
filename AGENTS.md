# turkisi-cad-agent · agent instructions

This repository is a model-agnostic agent hub for mechanical CAD, by Türkişi Engineering.
Claude Code, OpenAI Codex and Google Antigravity all read this file. It has three layers:

- `programs/`: one adapter per CAD program (program card, MCP definition, install, conventions, traps, verification).
- `skills/`: procedures in Agent Skills format (`SKILL.md`), one modelling skill per program plus cross-program skills.
- `knowledge/`: mechanical engineering reference cards, one topic per card, found through `knowledge/INDEX.md`.

`agents/` defines the roles of the design loop. `shared/` holds rules every skill uses.

## Hard rules

1. **Identify the CAD program first.** Load only that program's skill, program card and MCP server.
   Never load the skills of other programs. If no program is named and it cannot be inferred, ask.
2. **Units are mm** unless the program card (`programs/<program>/PROGRAM.md`, key `units`) says otherwise.
3. **Measure before you claim.** Never report a dimension, volume, mass, clearance or a pass without
   measuring it in the CAD program. If you cannot measure it, say so. See `shared/measure-before-claim.md`.
4. **Never edit generated folders or files**: `.claude/`, `.agents/`, `.codex/`, `.mcp.json`, `registry.json`,
   and the blocks between `<!-- BEGIN GENERATED -->` markers. Edit the source, then run `python tools/sync.py`.
5. **Stubs are not knowledge.** If a file has `status: stub` (or says "Bu dosya yayında birlikte doldurulacak"),
   tell the user it is a stub. Do not invent its content, numbers or install steps.
6. An MCP server is used only when `programs/<program>/mcp.json` has `"status": "active"`.
7. Never put keys, tokens or passwords in this repository. Local MCP servers listen on localhost only.

## Router: user mentions → skill → program card → MCP server

| User mentions | Skill | Program card | MCP server |
|---|---|---|---|
| SolidCraft | `cad-solidcraft` | `programs/solidcraft/PROGRAM.md` | `solidcraft` (`solidcraft-cli mcp`) |
| build123d, Python CAD, "Python ile parça" | `cad-build123d` | `programs/build123d/PROGRAM.md` | `build123d` (build123d-mcp) |
| FreeCAD | `cad-freecad` | `programs/freecad/PROGRAM.md` | `freecad` (freecad-mcp, FreeCAD must run) |
| Fusion 360, Fusion, Autodesk Fusion | `cad-fusion360` | `programs/fusion360/PROGRAM.md` | `fusion360` (fusion360-mcp-server, Fusion must run) |

For a CAD deliverable, use `using-cad-agent` and read `shared/workflow.md` even if the program is named.
When a task moves a model between two programs, load `step-exchange` plus the two program skills involved.

Each program has three layers with a primary upstream source (CAD program, MCP server, skills):
see the "Birincil kaynaklar" table in `programs/<program>/PROGRAM.md`. Prefer the upstream MCP and skills;
this hub fills the gaps.

## Optional presentation work

Only for an explicit Blender request, product render, exploded presentation, or assembly/mechanism animation,
open `blender/INDEX.md` and select the relevant topics there. Otherwise do not read, index, import or start
anything in `blender/`. Ordinary CAD views and sections stay on `views`. For CAD deliveries keep the source
CAD program and its review path, adding `render` and/or `animation` as requested. Standalone Blender shots
use the local CLI. The optional stdio registration lives under that module's own `programs/blender/`.

## Cross-program skills

| Skill | Use when |
|---|---|
| `using-cad-agent` | route a CAD job by intent, program, changes to geometry and requested outputs |
| `design-spec` | a new part is requested: write the specification before modelling |
| `cad-verify` | after every modelling step and before saying a part is done |
| `design-review` | a model is ready for an independent APPROVED / REVISE review |
| `dfm-review` | manufacturability for a chosen process (kalıp, sac metal, talaşlı imalat, 3B baskı) |
| `step-exchange` | exporting or importing STEP and other neutral files |
| `render-views` | standard views or render images are needed |
| `technical-drawing` | a dimensioned 2D drawing is needed (teknik resim) |
| `reverse-engineering` | rebuilding CAD from a part, scan, mesh or photos |

## CAD delivery gate (v1)

The main agent coordinates. Use `python tools/workflow.py plan` and the commands in `shared/workflow.md`.
Keep the original request in `out/<parca-adi>/REQUEST.md`. Start the job with `init`, dispatch each role
from `agents/README.md`, then `record` each handoff with its actual session ID.

| Task | Required path |
|---|---|
| model, edit (even one feature) | spec-writer → cad-modeler → verifier → design-reviewer |
| reverse (rebuild from evidence) | reverse-analyst → model path including independent source deviation review |
| review an existing design | spec-writer → verifier → design-reviewer, preserve the input |
| existing, no geometry change | only requested outputs → output-reviewer. Drawing needs the review path |

Add requested outputs to the chosen path. Include DFM when manufacturing is in scope.
Use separate sessions for modeler, verifier and design-reviewer. Give reviewers the original request,
the model and acceptance criteria before earlier conclusions. Require fresh measurements. Never simulate
independence by changing a role name. A producer cannot approve their own output. If separate agents are
unavailable, request independent human review and label the work as a draft until reviewed.
On KALDI fix the cause and remeasure. On REVISE record the finding before a new revision.
After a third failed design review stop and report the open findings. Never skip review for a small change.
**Before final delivery run `python tools/workflow.py check out/<parca-adi>` and require READY and exit 0.**
Otherwise report the blocker, any draft files and the next role. Output-only review grants no design approval.

## Knowledge cards

1. Read `knowledge/INDEX.md` (one row per card: id, title, domain, when_to_use, status).
2. Open only the card(s) whose `when_to_use` matches the task. Do not load whole domains.
3. Use numbers only from a card's "Sayılar" table, with the unit and source of that row.
   If the card is a stub or the number is missing, say so.
4. Check the result in CAD with the card's "CAD'de doğrula" recipe.

## Layout

```
AGENTS.md            this file (source of truth for all tools)
CLAUDE.md            imports AGENTS.md for Claude Code
programs/<program>/  PROGRAM.md, mcp.json, install-windows.md, smoke-test.md,
                     conventions.md, known-traps.md, verify.md, examples/
skills/<skill>/      SKILL.md, references/, scripts/
knowledge/<domain>/  one card per topic, index in knowledge/INDEX.md
agents/              role definitions of the design loop
shared/              units, measuring, output format, naming, security
templates/           templates for new skills, programs, cards, agents (not loaded)
tools/               sync.py, validate.py, workflow.py, evidence.py
examples/            finished example projects for people, not loaded during a job
tests/               tests and evals per skill (never inside skill folders)
.claude/ .agents/ .codex/ .mcp.json registry.json   GENERATED, do not edit
```

## Commands

- `python tools/sync.py`: regenerate tool-specific copies, MCP configs, registry and index tables.
- `python tools/sync.py --check`: verify generated files are up to date (CI runs this).
- `python tools/validate.py`: check frontmatter, file sets, links and style rules.

- `python -m unittest discover -s tests` runs the software regression suite.

After editing sources run sync, sync --check, validate and the regression suite.
