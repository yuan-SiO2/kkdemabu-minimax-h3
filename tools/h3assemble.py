#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""h3assemble — 把并行 worker 写出的分片合并成阶段三正式产物。

    python tools/h3assemble.py <项目目录>

读：`骨架.json`（作品名／生成语言）、`shards/*.json`（每片装自己那几镜）、
    `阶段二事件档案.json`（只取集界注释原文）。
写：`阶段三视频文本.json`，按 `编号` 排序、集界注释照抄不改字。
合并完自动跑一遍 h3check（--stage 3 --strict）。
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(errors="replace")
    except Exception:
        pass

MARK = re.compile(r"//\*\*第(\d+)集，共 (\d+) 分镜，本集约 (\d+) 秒\*\*//")


def strip_jsonc(text):
    out, i, n = [], 0, len(text)
    in_str = esc = False
    while i < n:
        ch = text[i]
        if in_str:
            out.append(ch)
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            i += 1
            continue
        if ch == '"':
            in_str = True
            out.append(ch)
            i += 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "/":
            while i < n and text[i] != "\n":
                i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def load_jsonc(path):
    with open(path, encoding="utf-8") as f:
        return json.loads(strip_jsonc(f.read()))


def load_shards(shard_dir):
    shots = []
    for p in sorted(glob.glob(os.path.join(shard_dir, "*.json"))):
        data = load_jsonc(p)
        seq = data.get("分镜序列") if isinstance(data, dict) else data
        if not isinstance(seq, list):
            raise SystemExit(f"分片格式不对（应为 {{'分镜序列':[…]}}）：{p}")
        for s in seq:
            s["__shard__"] = os.path.basename(p)
            shots.append(s)
    return shots


def main(argv=None):
    ap = argparse.ArgumentParser(description="合并阶段三分片")
    ap.add_argument("project")
    ap.add_argument("--out", default="阶段三视频文本.json")
    ap.add_argument("--no-check", action="store_true")
    a = ap.parse_args(argv)

    proj = os.path.abspath(a.project)
    shard_dir = os.path.join(proj, "shards")
    if not os.path.isdir(shard_dir):
        raise SystemExit(f"没有分片目录：{shard_dir}")

    shots = load_shards(shard_dir)
    if not shots:
        raise SystemExit("分片为空")

    nums = [s.get("编号") for s in shots]
    if len(set(nums)) != len(nums):
        dup = sorted({x for x in nums if nums.count(x) > 1})
        raise SystemExit(f"编号重复：{dup}（两片写了同一镜）")
    shots.sort(key=lambda s: s["编号"])
    got = [s["编号"] for s in shots]
    if got != list(range(1, len(got) + 1)):
        raise SystemExit(f"装配后编号不连续：{got[:12]}…缺 {set(range(1, max(got)+1)) - set(got)}")

    # 作品名／生成语言：骨架优先
    name, lang = "作品名", "中文版"
    spine = os.path.join(proj, "骨架.json")
    if os.path.exists(spine):
        sp = load_jsonc(spine)
        name = sp.get("作品名", name)
        lang = sp.get("生成语言", lang)

    # 集界注释：照抄阶段二原文
    marks = []
    arch = os.path.join(proj, "阶段二事件档案.json")
    if os.path.exists(arch):
        with open(arch, encoding="utf-8") as f:
            marks = MARK.findall(f.read())
    if marks and sum(int(n) for _, n, _ in marks) != len(shots):
        raise SystemExit(f"集界注释分镜合计 {sum(int(n) for _, n, _ in marks)} ≠ 分片镜数 {len(shots)}")

    # 每集起始下标
    ep_at = {}
    idx0 = 0
    for e, n, sec in marks:
        ep_at[idx0] = f"第{e}集，共 {n} 分镜，本集约 {sec} 秒"
        idx0 += int(n)

    lines = ["{",
             f'  "作品名": {json.dumps(name, ensure_ascii=False)},',
             f'  "生成语言": {json.dumps(lang, ensure_ascii=False)},',
             '  "分镜序列": [']
    for i, shot in enumerate(shots):
        shot = {k: v for k, v in shot.items() if k != "__shard__"}
        if i in ep_at:
            lines.append(f"    //**{ep_at[i]}**//")
        block = json.dumps(shot, ensure_ascii=False, indent=2)
        block = "\n".join("    " + ln for ln in block.splitlines())
        lines.append(block + ("," if i < len(shots) - 1 else ""))
    lines += ["  ]", "}"]
    text = "\n".join(lines) + "\n"

    out = os.path.join(proj, a.out)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"装配完成：{out}（{len(shots)} 镜，{len(marks)} 集）")

    if not a.no_check:
        tool = os.path.join(os.path.dirname(os.path.abspath(__file__)), "h3check.py")
        r = subprocess.run([sys.executable, tool, out, "--stage", "3", "--strict"],
                           capture_output=True, text=True, encoding="utf-8")
        sys.stdout.write(r.stdout)
        if r.returncode != 0:
            print("校验未过，按上面报的行号改分片后重跑装配。")
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
