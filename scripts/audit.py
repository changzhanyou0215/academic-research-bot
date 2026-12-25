#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Quality gate for the Academic Research Bot prompt pack.

Checks (all read-only):
  1. encoding  : UTF-8, no BOM, no U+FFFD, LF newlines only
  2. structure : 11 prompts with required frontmatter keys, 10 templates, 4 docs
  3. identity  : prompt ids match config/academic-research-bot.json and id-registry.md
  4. refs      : T01-T10, HB-*, G1-G5, L1-L7 referenced in prompts exist in registry
  5. tables    : markdown tables outside code fences have a consistent column count
  6. hygiene   : no personal paths, no live tokens, no TODO/FIXME leftovers

Exit code 0 = clean, 1 = findings.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROMPTS = ROOT / "prompts"
TEMPLATES = ROOT / "templates"
CONFIG = ROOT / "config" / "academic-research-bot.json"
REGISTRY = ROOT / "config" / "id-registry.md"
DOCS = [ROOT / "workflows" / "全流程DAG.md", ROOT / "bot.md", ROOT / "README.md"]

REQUIRED_FM = ["id", "name", "role", "upstream", "downstream", "outputs"]
FENCE_RE = re.compile(r"^\s*(```|~~~)")
TOKEN_RE = re.compile(r"\b(dsb_live_|dsh_live_|ghp_|gho_|sk-[A-Za-z0-9]{16,})")
PERSONAL_RE = re.compile(r"C:\\Users\\|/Users/[a-z]|changzhanyou|Desktop\\")
TODO_RE = re.compile(r"\b(TODO|FIXME|XXX|TBD)\b")

findings: list[str] = []


def add(path: Path, msg: str) -> None:
    try:
        rel = path.relative_to(ROOT).as_posix()
    except ValueError:
        rel = str(path)
    findings.append(f"{rel}: {msg}")


def read_text(path: Path) -> str:
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        add(path, "UTF-8 BOM present")
    if b"\r\n" in raw:
        add(path, "CRLF newline present")
    text = raw.decode("utf-8", "replace")
    if "\ufffd" in text:
        add(path, "U+FFFD replacement character present")
    return text


def parse_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    head = text[3:end].strip("\n")
    meta = {}
    for line in head.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, text[end + 4:].lstrip("\n")


def check_tables(path: Path, text: str) -> None:
    """Tables outside fenced code blocks must keep one column count per table."""
    in_fence = False
    table_cols: int | None = None
    table_start = 0
    for i, line in enumerate(text.splitlines(), 1):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            table_cols = None
            continue
        if in_fence:
            continue
        s = line.strip()
        if s.startswith("|") and s.endswith("|") and len(re.findall(r"(?<!\\)\|", s)) >= 2:
            cols = len(re.findall(r"(?<!\\)\|", s)) - 1
            if table_cols is None:
                table_cols, table_start = cols, i
            elif cols != table_cols:
                add(path, f"table column mismatch at line {i} (started line {table_start} with {table_cols} cols, got {cols})")
                table_cols = None
        else:
            table_cols = None


def main() -> int:
    # ---- collect -----------------------------------------------------------
    prompt_files = sorted(PROMPTS.glob("*.md"))
    template_files = sorted(TEMPLATES.glob("*.md"))
    if len(prompt_files) != 11:
        findings.append(f"prompts/: expected 11 files, found {len(prompt_files)}")
    if len(template_files) != 10:
        findings.append(f"templates/: expected 10 files, found {len(template_files)}")

    registry_text = read_text(REGISTRY)
    config = json.loads(CONFIG.read_text(encoding="utf-8"))

    ids_from_prompts: dict[str, str] = {}
    prompt_texts: dict[str, str] = {}
    for p in prompt_files:
        text = read_text(p)
        prompt_texts[p.name] = text
        meta, body = parse_frontmatter(text)
        for key in REQUIRED_FM:
            if not meta.get(key):
                add(p, f"frontmatter missing '{key}'")
        pid = meta.get("id", "")
        if pid in ids_from_prompts:
            add(p, f"duplicate id {pid} (also {ids_from_prompts[pid]})")
        ids_from_prompts[pid] = p.name
        if len(re.findall(r"^## ", body, flags=re.M)) < 9:
            add(p, f"expected at least 9 level-2 sections, found {len(re.findall(r'^## ', body, flags=re.M))}")
        check_tables(p, text)

    # ---- frontmatter cross references --------------------------------------
    known_ids = set(ids_from_prompts)
    for name, text in prompt_texts.items():
        meta, _ = parse_frontmatter(text)
        for key in ("upstream", "downstream"):
            raw = meta.get(key, "")
            if raw.startswith("[") and raw.endswith("]"):
                for it in [x.strip() for x in raw[1:-1].split(",") if x.strip()]:
                    if it != "用户" and it not in known_ids:
                        add(PROMPTS / name, f"frontmatter {key} references unknown bot '{it}'")
            else:
                add(PROMPTS / name, f"frontmatter {key} is not a list: {raw!r}")

    # ---- identity vs config / registry ------------------------------------
    cfg_ids = set()
    bots = config.get("bots") or []
    if isinstance(bots, dict):
        bots = list(bots.values())
    for b in bots:
        if isinstance(b, dict) and b.get("id"):
            cfg_ids.add(b["id"])
    orch = config.get("orchestrator")
    if isinstance(orch, dict) and orch.get("id"):
        cfg_ids.add(orch["id"])
    if cfg_ids and cfg_ids != set(ids_from_prompts):
        findings.append(f"config ids != prompt ids: only-config={sorted(cfg_ids - set(ids_from_prompts))} only-prompts={sorted(set(ids_from_prompts) - cfg_ids)}")
    for pid in ids_from_prompts:
        if pid and f"`{pid}`" not in registry_text and pid not in registry_text:
            findings.append(f"id {pid} missing from config/id-registry.md")

    # ---- references --------------------------------------------------------
    tpl_ids = {p.name.split("-")[0] for p in template_files}
    hb_defined = set(re.findall(r"HB-\d\d-[A-Z0-9-]+", registry_text))
    gates_defined = set(re.findall(r"\bG[1-5]\b", registry_text))
    loops_defined = set(re.findall(r"\bL[1-7]\b", registry_text))
    for name, text in prompt_texts.items():
        p = PROMPTS / name
        for t in set(re.findall(r"\bT\d\d\b", text)):
            if t <= "T10" and t not in tpl_ids:
                add(p, f"references missing template {t}")
        for hb in set(re.findall(r"HB-\d\d-[A-Z0-9-]+", text)):
            if hb not in hb_defined and not any(hb.startswith(d) for d in hb_defined):
                add(p, f"references unregistered handoff {hb}")
        for g in set(re.findall(r"\bG[1-5]\b", text)):
            if g not in gates_defined:
                add(p, f"references undefined gate {g}")
        for l in set(re.findall(r"\bL[1-7]\b", text)):
            if l not in loops_defined:
                add(p, f"references undefined loop {l}")

    # ---- templates / docs --------------------------------------------------
    for p in template_files:
        text = read_text(p)
        check_tables(p, text)
    for p in DOCS:
        if not p.exists():
            findings.append(f"missing doc {p.relative_to(ROOT).as_posix()}")
            continue
        text = read_text(p)
        check_tables(p, text)

    # ---- hygiene -----------------------------------------------------------
    for p in list(PROMPTS.glob("*.md")) + list(TEMPLATES.glob("*.md")) + DOCS + [REGISTRY, CONFIG]:
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        if TOKEN_RE.search(text):
            add(p, "contains a live-looking token")
        if PERSONAL_RE.search(text):
            add(p, "contains a personal path or username")
        for ln, line in enumerate(text.splitlines(), 1):
            if TODO_RE.search(line) and not any(w in line for w in ("禁止", "不得", "不合规", "裸占位符", "占位符", "re.compile", "TODO_RE")):
                add(p, f"TODO/FIXME marker at line {ln}")

    # ---- report ------------------------------------------------------------
    print(f"prompts={len(prompt_files)} templates={len(template_files)} findings={len(findings)}")
    for f in findings:
        print("  - " + f)
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main())
