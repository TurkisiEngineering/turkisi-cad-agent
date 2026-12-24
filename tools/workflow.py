#!/usr/bin/env python3
"""Plan CAD roles, seal handoffs and check a job before delivery. Python 3.11+."""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

from evidence import fingerprint, proof, require, vt

ROUTES = {
    "model": ["spec", "model", "verify", "review"],
    "edit": ["spec", "model", "verify", "review"],
    "reverse": ["intake", "spec", "model", "verify", "review"],
    "review": ["spec", "verify", "review"],
    "existing": [],
}
OUTPUTS = ["measure", "dfm", "step", "drawing", "views", "render", "animation"]
ROLES = {
    "intake": "reverse-analyst", "spec": "spec-writer", "model": "cad-modeler",
    "verify": "verifier", "review": "design-reviewer", "measure": "verifier",
    "dfm": "dfm-reviewer", "step": "step-exchange (skill)", "drawing": "drafter",
    "views": "renderer", "render": "renderer", "animation": "renderer",
    "output-review": "output-reviewer",
}
PROGRAMS = Path(__file__).resolve().parents[1] / "programs"
STATE = "WORKFLOW.json"


def route(task, outputs):
    require(task in ROUTES and isinstance(outputs, list) and set(outputs) <= set(OUTPUTS), "Geçersiz rota")
    require(len(set(outputs)) == len(outputs), "Yinelenen çıktı")
    require(task != "existing" or outputs, "Mevcut model için en az bir çıktı seçin")
    require(task != "existing" or "drawing" not in outputs, "Teknik resim için review rotasını kullanın")
    require(task == "existing" or "measure" not in outputs, "Tasarım rotaları zaten verify içerir")
    return ROUTES[task] + [o for o in OUTPUTS if o in outputs] + (["output-review"] if outputs else [])


def revision(model):
    match = re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*-r([1-9]\d*)\.[a-zA-Z0-9]+", model)
    require(match, "Model adı <parca-adi>-r<n>.<uzantı> biçiminde olmalı")
    return int(match[1])


def check_program(name):
    require(re.fullmatch("[a-z0-9-]+", name), "Geçersiz program adı")
    adapter = PROGRAMS / name
    mcp = json.loads((adapter / "mcp.json").read_text(encoding="utf-8"))
    if mcp["status"] != "active":
        card = (adapter / "PROGRAM.md").read_text(encoding="utf-8")
        require(re.search(r"^route: (?:mcp\+)?python\s*$", card, re.M),
                f"{name} MCP stub, çalıştırılabilir yol yok")


def save(root, job):
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=root, delete=False) as f:
        json.dump(job, f, ensure_ascii=False, indent=2)
        f.write("\n")
    Path(f.name).replace(root / STATE)


def inputs(root, job):
    files, _ = proof(root, job, "input")
    return {"task": job["task"], "program": job["program"], "outputs": job["outputs"],
            "model": job["model"], "files": files}


def independent(job, stage, actor):
    require(isinstance(actor, str) and actor.strip(), "Gerçek ajan oturumu veya insan kimliği gerekli")
    authors = {s: a["actor"].strip().casefold() for s, a in job["records"].items()}
    key = actor.strip().casefold()
    others = {
        "verify": ["model"],
        "review": ["intake", "spec", "model", "verify"],
        "output-review": [*OUTPUTS, "model", "verify"],
    }.get(stage, [])
    require(not any(authors.get(s) == key for s in others), f"{stage}: bağımsız oturum gerekli")
    if stage in {"review", "verify", "output-review"}:
        for old in job["history"]:
            require(all(old["records"].get(s, {}).get("actor", "").strip().casefold() != key
                        for s in others), f"{stage}: önceki revizyonda üretici olan ajan inceleyemez")


def inspect(root, job):
    """Recompute the plan and every recorded proof. Never trust a cached pass flag."""
    require(job["version"] == 1 and job["revision"] == revision(job["model"]), "Geçersiz revizyon")
    stages = route(job["task"], job["outputs"])
    if job["program"] == "blender":
        require(job["task"] == "existing" and set(job["outputs"]) <= {"render", "animation"}
                and Path(job["model"]).suffix.lower() in {".step", ".stp", ".glb", ".stl"},
                "Blender yalnız hazır modelden render veya animation üretir")
        require((PROGRAMS.parent / "blender" / "run.py").is_file(), "Blender modülü eksik")
    else:
        check_program(job["program"])
    require(job["inputs"] == inputs(root, job), "İstek, kaynak, program veya kapsam değişti")
    k = 1
    for i, old in enumerate(job["history"]):
        require(old["revision"] == job["revision"] - len(job["history"]) + i, "Hatalı revizyon geçmişi")
        review = old["records"].get("review")
        if review:
            name = f"REVIEW_R{k}.md"
            require(review["hashes"][name] == fingerprint(root, [root / name])[name],
                    f"Önceki inceleme kaydı değişti: {name}")
            k += 1
    require(job["round"] == k and 1 <= k <= 3, "İnceleme turu geçersiz")
    records = job["records"]
    require(list(records) == stages[:len(records)], "Eksik veya sıra dışı devir")
    for stage, recorded in records.items():
        independent(job, stage, recorded["actor"])
        hashes, verdict = proof(root, job, stage)
        require(hashes == recorded["hashes"] and verdict == recorded["verdict"],
                f"{stage}: dosya değişti, yeniden doğrulayın")
        if verdict == "REVISE":
            require(stage == list(records)[-1], "REVISE sonrası geçersiz devir")
            return "ESCALATE" if k == 3 else "REVISE"
    return stages[len(records)] if len(records) < len(stages) else "READY"


def initialize(root, args):
    require(not (root / STATE).exists(), f"{STATE} zaten var, kayıtların üzerine yazılmaz")
    require(not list(root.glob("REVIEW_R*.md")), "Eski inceleme var, yeni iş klasörü kullanın")
    job = dict(version=1, task=args.task, program=args.program, outputs=args.outputs, model=args.model,
               revision=revision(args.model), round=1, history=[], records={})
    job["inputs"] = inputs(root, job)
    return job


def revise(root, job, model):
    require(job["task"] in {"model", "edit", "reverse"}, "Kaynak modeli değiştirmek için edit işi açın")
    require("model" in job["records"], "Önce model kaydını tamamlayın")
    require(revision(model) == job["revision"] + 1 and model.rsplit("-r", 1)[0] == job["model"].rsplit("-r", 1)[0],
            "Aynı parçanın bir sonraki revizyonunu kullanın")
    if "review" in job["records"]:
        require(job["round"] < 3, "ESCALATE")
        job["round"] += 1
    job["history"].append({"revision": job["revision"], "model": job["model"], "records": job["records"]})
    job.update(model=model, revision=revision(model), records={})
    job["inputs"] = inputs(root, job)


def run(args):
    if args.command == "plan":
        for stage in route(args.task, args.outputs):
            print(f"{stage:16} {ROLES[stage]}")
        if {"render", "animation"}.intersection(args.outputs):
            print("Blender için blender/INDEX.md dosyasını açın.")
        return 0
    root = args.directory.resolve(strict=True)
    if args.command == "init":
        job = initialize(root, args)
    else:
        job = json.loads((root / STATE).read_text(encoding="utf-8"), object_pairs_hook=vt.unique_object)
    stage = inspect(root, job)
    if args.command == "record":
        require(stage == args.stage, f"Beklenen aşama: {stage}")
        independent(job, stage, args.actor)
        n, k = job["revision"], job["round"]
        if stage in OUTPUTS:
            require(not (root / f"OUTPUT_REVIEW_R{n}.md").exists(),
                    "Önce eski çıktı incelemesini arşivleyin. Yeni karar son çıktıdan sonra yazılır.")
        if stage == "verify":
            require(not (root / f"REVIEW_R{k}.md").exists() and not (root / f"rechecked-r{n}.json").exists(),
                    "Bu turda inceleme kanıtları doğrulama kaydından sonra oluşturulmalı")
        hashes, verdict = proof(root, job, stage)
        job["records"][stage] = {"actor": args.actor.strip(), "verdict": verdict, "hashes": hashes}
    elif args.command == "revise":
        revise(root, job, args.model)
    elif args.command == "redo-outputs":
        require(any(s in job["records"] for s in OUTPUTS), "Kayıtlı çıktı yok")
        job["records"] = {s: data for s, data in job["records"].items() if s in ROUTES[job["task"]]}
    if args.command != "check":
        stage = inspect(root, job)
        save(root, job)
    print(f"r{job['revision']} | tur {job['round']}/3 | {stage} {ROLES.get(stage, '')}".rstrip())
    if stage == "READY":
        scope = "yalnız çıktı" if job["task"] == "existing" else "tasarım"
        print(f"Kapsam: {scope} | {job['model']} | {', '.join(job['outputs'])}")
    if args.command == "check":
        return int(stage != "READY")
    return int(stage in {"REVISE", "ESCALATE"})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="command", required=True)
    for name in ("plan", "init", "record", "check", "revise", "redo-outputs"):
        action = actions.add_parser(name)
        if name != "plan":
            action.add_argument("directory", type=Path)
        if name in {"plan", "init"}:
            action.add_argument("--task", required=True, choices=ROUTES)
            action.add_argument("--outputs", nargs="+", choices=OUTPUTS, default=[])
        if name == "init":
            action.add_argument("--program", required=True)
        if name in {"init", "revise"}:
            action.add_argument("--model", required=True)
        if name == "record":
            action.add_argument("stage", choices=ROLES)
            action.add_argument("--actor", required=True)
    try:
        return run(parser.parse_args(argv))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, ArithmeticError, IndexError) as e:
        print(f"BLOCKED | {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
