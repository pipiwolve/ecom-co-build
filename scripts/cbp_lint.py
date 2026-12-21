#!/usr/bin/env python3
"""CBP（共建提案）字段校验：零依赖，只用标准库。

用法：
    python3 scripts/cbp_lint.py docs/03-prd/proposals      # 校验目录下所有 .md
    python3 scripts/cbp_lint.py path/to/CBP-001.md         # 校验单个文件

退出码：0 全部通过；1 有缺失；2 参数/路径错误。
"""
from __future__ import annotations

import sys
from pathlib import Path

REQUIRED_SECTIONS = (
    "背景",
    "用户与行为",
    "验收条件",
    "依据",
    "优先级",
    "依赖与待澄清",
)
MIN_SECTION_CHARS = 10


def parse_sections(text: str) -> dict[str, str]:
    """按 '## 标题' 切分正文，只取二级标题，键为标题文字（去空白）。"""
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("## "):
            current = stripped[3:].strip()
            sections.setdefault(current, [])
        elif current is not None:
            sections[current].append(line)
    return {k: "\n".join(v).strip() for k, v in sections.items()}


def check_text(text: str) -> list[str]:
    """返回问题列表；空列表表示通过。"""
    sections = parse_sections(text)
    problems: list[str] = []
    for name in REQUIRED_SECTIONS:
        if name not in sections:
            problems.append(f"缺少章节：## {name}")
            continue
        body = sections[name].strip()
        if len(body) < MIN_SECTION_CHARS:
            problems.append(f"章节内容过短：## {name}（需 ≥{MIN_SECTION_CHARS} 字）")
    return problems


def iter_targets(root: Path) -> list[Path]:
    if root.is_file():
        return [root]
    return sorted(p for p in root.glob("*.md"))


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip())
        return 2
    root = Path(argv[1])
    if not root.exists():
        print(f"路径不存在：{root}")
        return 2
    targets = iter_targets(root)
    if not targets:
        print(f"没有找到 .md 文件：{root}")
        return 2

    failed = 0
    for path in targets:
        problems = check_text(path.read_text(encoding="utf-8"))
        if problems:
            failed += 1
            print(f"[不通过] {path}")
            for p in problems:
                print(f"  - {p}")
        else:
            print(f"[通过] {path}")
    print(f"\n共 {len(targets)} 个提案，{len(targets) - failed} 通过，{failed} 不通过。")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
