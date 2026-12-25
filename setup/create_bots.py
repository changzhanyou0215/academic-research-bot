#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""在 DS Bot 里一键创建「学术研究Bot」团队的 11 个 Bot + 1 个群聊。

前置（只需做一次）：
  1. 打开 DS Bot → 设置 → 本地 API 服务 → 启用本地 API 服务
  2. 新建令牌：勾选范围 team:manage（会要求确认高风险权限），生成后立即复制
  3. 把令牌粘贴到 setup/api_token.txt（只放令牌本身，一行）

用法：
  python setup/create_bots.py --emit-instructions   # 只生成 setup/instructions/*.txt（不联网）
  python setup/create_bots.py --dry-run             # 打印将要创建的 Bot，不调用 API
  python setup/create_bots.py                       # 真正创建 11 个 Bot + 群聊
  python setup/create_bots.py --update              # 已存在同名 Bot 时改为更新其 instructions

脚本不会打印令牌；令牌只从环境变量 DS_BOT_API_TOKEN 或 setup/api_token.txt 读取。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
PROMPTS = ROOT / "prompts"
SETUP = ROOT / "setup"
INSTR_DIR = SETUP / "instructions"
ENDPOINT_FILE = Path.home() / ".ds-bot" / "api-endpoint.json"
TOKEN_FILE = SETUP / "api_token.txt"
GROUP_NAME = "学术研究Bot"
ORCHESTRATOR_ID = "bot-00-orchestrator"

INSTRUCTION_TEMPLATE = """你是「{name}」，{role}。

【每轮任务第一步｜必须】用文件读取工具完整读取并严格执行你的角色提示词：
{prompt_path}
那是你的完整系统提示词（角色定位、输入/输出契约、工作流程、硬规则、禁止事项、模板映射）。本说明只是索引；两者不一致时，以提示词文件为准。提示词较长时须分段读完再动手，不得只读开头。

【项目根目录】{root}
- config/id-registry.md —— Bot 编号、交接物 HB-*、闸门 G1–G5、阶段自检 C1–C4、回环 L1–L7 的权威定义
- workflows/全流程DAG.md —— 执行顺序、并行规则与剧本 P1–P8
- templates/T01–T10 —— 各 Bot 的填空模板（按提示词里「对应模板」的编号取用）
- prompts/ —— 团队其余 Bot 的提示词（需要对接接口时查阅）

{team_line}

【不可违反】不编造文献、DOI、页码、数据或统计结果；缺信息一律写【需用户补充/核验】；不替用户代写论文正文、不伪造审稿意见；不提供规避查重或伪造同行评审的方法；无法核验的结论必须明说无法核验。
"""

TEAM_LEAD = "【协作】你是团队的主理人Bot（调度中枢）：负责识别意图、拆解任务、派单给 10 个专业 Bot、把守 G1–G5 闸门并整合交付；其他 Bot 向你回报，冲突由你裁决。"
TEAM_MEMBER = "【协作】你属于 11 个 Bot 组成的「学术研究Bot」团队，在群聊中由主理人Bot（00）调度。非本职请求不要越权代做，说明应由哪个 Bot 处理并回报主理人Bot。"


def parse_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    head = text[3:end].strip("\n")
    body = text[end + 4:].lstrip("\n")
    meta: dict[str, str] = {}
    for line in head.splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        meta[k.strip()] = v.strip()
    return meta, body


def load_bots() -> list[dict]:
    bots = []
    for path in sorted(PROMPTS.glob("*.md")):
        meta, body = parse_frontmatter(path.read_text(encoding="utf-8"))
        if "name" not in meta:
            continue
        bots.append({
            "id": meta.get("id", ""),
            "name": meta["name"],
            "role": meta.get("role", ""),
            "file": str(path),
            "body": body,
        })
    return bots


def instruction_for(bot: dict) -> str:
    team_line = TEAM_LEAD if bot["id"] == ORCHESTRATOR_ID else TEAM_MEMBER
    return INSTRUCTION_TEMPLATE.format(
        name=bot["name"], role=bot["role"], prompt_path=bot["file"],
        root=str(ROOT), team_line=team_line,
    ).strip() + "\n"


def emit_instructions(bots: list[dict]) -> None:
    INSTR_DIR.mkdir(parents=True, exist_ok=True)
    for i, bot in enumerate(bots):
        stem = Path(bot["file"]).stem
        out = INSTR_DIR / f"{stem}.txt"
        with open(out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(instruction_for(bot))
        print(f"  {out.relative_to(ROOT)}  ({len(instruction_for(bot))} 字)")


def read_token() -> str:
    token = os.environ.get("DS_BOT_API_TOKEN", "").strip()
    if token:
        return token
    if TOKEN_FILE.exists():
        for line in TOKEN_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                return line
    return ""


def base_url() -> str:
    if ENDPOINT_FILE.exists():
        try:
            data = json.loads(ENDPOINT_FILE.read_text(encoding="utf-8"))
            if data.get("baseUrl"):
                return str(data["baseUrl"]).rstrip("/")
        except Exception:
            pass
    return "http://127.0.0.1:17830"


def call(method: str, url: str, token: str, payload: dict | None = None) -> tuple[int, dict | list | str]:
    data = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read().decode("utf-8", "replace")
            try:
                return resp.status, json.loads(raw)
            except Exception:
                return resp.status, raw
    except urllib.error.HTTPError as err:
        raw = err.read().decode("utf-8", "replace")
        try:
            return err.code, json.loads(raw)
        except Exception:
            return err.code, raw


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--emit-instructions", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--update", action="store_true")
    args = ap.parse_args()

    bots = load_bots()
    if len(bots) != 11:
        print(f"[!] prompts/ 里找到 {len(bots)} 个带 frontmatter 的提示词文件（期望 11 个）")

    if args.emit_instructions:
        print("生成 setup/instructions/*.txt：")
        emit_instructions(bots)
        return 0

    if args.dry_run:
        for b in bots:
            print(f"- {b['name']}  ({b['id']})")
            print("   role:", b["role"][:80])
            print("   instructions:", len(instruction_for(b)), "字 ->", Path(b["file"]).name)
        return 0

    token = read_token()
    if not token:
        print("缺少令牌：请先在 DS Bot → 设置 → 本地 API 服务 启用并新建令牌（含 team:manage），")
        print(f"再把令牌粘贴到 {TOKEN_FILE}")
        return 2
    base = base_url()
    print(f"API: {base}")

    status, existing = call("GET", f"{base}/v1/bots", token)
    if status != 200:
        print(f"[!] GET /v1/bots -> {status}: {existing}")
        print("    检查：本地 API 服务是否已启用、令牌是否含 team:manage 范围。")
        return 3
    if isinstance(existing, dict):
        items = existing.get("bots") or existing.get("data") or []
    else:
        items = existing if isinstance(existing, list) else []
    by_name = {b.get("name"): b for b in items if isinstance(b, dict)}

    created: list[dict] = []
    for bot in bots:
        instr = instruction_for(bot)
        old = by_name.get(bot["name"])
        if old and not args.update:
            print(f"= 已存在，跳过：{bot['name']}")
            created.append({"id": old.get("id"), "name": bot["name"]})
            continue
        if old and args.update:
            st, res = call("PATCH", f"{base}/v1/bots/{old['id']}", token, {"role": bot["role"], "instructions": instr})
            print(("~ 已更新：" if st < 300 else f"[!] 更新失败 {st}：") + bot["name"], "" if st < 300 else res)
            created.append({"id": old["id"], "name": bot["name"]})
            continue
        st, res = call("POST", f"{base}/v1/bots", token, {"name": bot["name"], "role": bot["role"], "instructions": instr})
        if st >= 300:
            print(f"[!] 创建失败 {st}：{bot['name']} -> {res}")
            continue
        bid = res.get("id") if isinstance(res, dict) else None
        created.append({"id": bid, "name": bot["name"]})
        print(f"+ 已创建：{bot['name']}  id={bid}")

    lead = next((c for c in created if c["name"] == "主理人Bot"), None)
    members = [c["id"] for c in created if c.get("id")]
    if members:
        st, res = call("POST", f"{base}/v1/groups", token, {
            "name": GROUP_NAME, "members": members,
            **({"admin": lead["id"]} if lead and lead.get("id") else {}),
        })
        print(("+ 已创建群聊：" if st < 300 else f"[!] 群聊创建失败 {st}：") + GROUP_NAME, res if st >= 300 else "")
    mapping = SETUP / "created_bots.json"
    mapping.write_text(json.dumps(created, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"映射已保存：{mapping}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
