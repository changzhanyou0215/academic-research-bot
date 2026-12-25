#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Build plugin/academic-research-pack/data.json from the prompt pack.

Sources (single source of truth, never hand-edited):
  prompts/*.md                 -> bots[].prompt  (+ frontmatter metadata)
  templates/*.md               -> templates[].content
  config/academic-research-bot.json -> stages, gates, loops, playbooks
  workflows/全流程DAG.md / config/id-registry.md / bot.md -> docs[]

Run:  python scripts/build_plugin_data.py
"""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN_DIR = ROOT / "plugin" / "academic-research-pack"
OUT = PLUGIN_DIR / "data.json"
CONFIG = ROOT / "config" / "academic-research-bot.json"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def parse_frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    meta: dict = {}
    for line in text[3:end].strip("\n").splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        if value.startswith("[") and value.endswith("]"):
            meta[key.strip()] = [v.strip() for v in value[1:-1].split(",") if v.strip()]
        else:
            meta[key.strip()] = value
    return meta


def build() -> dict:
    cfg = json.loads(read(CONFIG))

    bots = []
    for path in sorted((ROOT / "prompts").glob("*.md")):
        text = read(path)
        fm = parse_frontmatter(text)
        bots.append({
            "id": fm.get("id", path.stem),
            "name": fm.get("name", path.stem),
            "role": fm.get("role", ""),
            "upstream": fm.get("upstream", []),
            "downstream": fm.get("downstream", []),
            "outputs": fm.get("outputs", []),
            "gates": fm.get("gates", []),
            "file": path.relative_to(ROOT).as_posix(),
            "prompt": text,
        })

    # enrich with config metadata (stage, duties, index)
    cfg_bots = {b["id"]: b for b in cfg.get("bots", [])}
    orch = cfg.get("orchestrator", {})
    for b in bots:
        if b["id"] == orch.get("id"):
            b.update({"index": 0, "stage": "Z", "duties": ["意图识别与路由", "任务拆解", "调度与闸门", "整合交付"]})
            continue
        extra = cfg_bots.get(b["id"], {})
        b["index"] = extra.get("index", 99)
        b["stage"] = extra.get("stage", "")
        b["duties"] = extra.get("duties", [])
    bots.sort(key=lambda x: (x["index"], x["id"]))

    templates = []
    for path in sorted((ROOT / "templates").glob("*.md")):
        stem = path.stem
        code, _, name = stem.partition("-")
        templates.append({
            "id": code,
            "name": name,
            "file": path.relative_to(ROOT).as_posix(),
            "content": read(path),
        })

    pipeline = cfg.get("pipeline", {})
    stage_codes = orch.get("stageCodes", {})
    aliases = pipeline.get("stageAliases", {})
    stages = [
        {"code": code, "label": stage_codes.get(code, alias), "alias": alias}
        for code, alias in aliases.items()
    ]

    docs = [
        {"id": "dag", "name": "全流程 DAG 与交接契约", "file": "workflows/全流程DAG.md", "content": read(ROOT / "workflows" / "全流程DAG.md")},
        {"id": "registry", "name": "ID 与术语登记册", "file": "config/id-registry.md", "content": read(ROOT / "config" / "id-registry.md")},
        {"id": "bot", "name": "DS Bot 使用说明", "file": "bot.md", "content": read(ROOT / "bot.md")},
    ]

    return {
        "meta": {
            "name": cfg.get("name", "学术研究Bot"),
            "nameEn": cfg.get("nameEn", "Academic Research Bot"),
            "version": cfg.get("version", "1.0.0"),
            "tagline": cfg.get("tagline", ""),
            "description": cfg.get("description", ""),
            "generated": date.today().isoformat(),
            "counts": {"bots": len(bots), "templates": len(templates), "docs": len(docs)},
        },
        "stages": stages,
        "mainChain": pipeline.get("mainChain", []),
        "executionOrder": pipeline.get("executionOrder", []),
        "gates": pipeline.get("gates", []),
        "loops": pipeline.get("loops", []),
        "playbooks": cfg.get("playbooks", []),
        "starterPrompts": cfg.get("starterPrompts", []),
        "bots": bots,
        "templates": templates,
        "docs": docs,
    }


def main() -> None:
    data = build()
    PLUGIN_DIR.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    kb = OUT.stat().st_size / 1024
    print(f"wrote {OUT.relative_to(ROOT)}  ({kb:.0f} KB)  bots={len(data['bots'])} templates={len(data['templates'])} docs={len(data['docs'])}")


if __name__ == "__main__":
    main()
