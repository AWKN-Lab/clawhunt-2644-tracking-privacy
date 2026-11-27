#!/usr/bin/env python3
"""校验收集清单文档：13 个注册事件逐项在表里，且用途与保留期非空。

解析 ``docs/COLLECTION-CHECKLIST.md`` 的 Markdown 表格（``| 事件 |
说明 | 用途 | 保留期限 | 是否关联身份 |``），逐个核对
``src/tracking/events.py`` 的注册表；缺事件、用途空、保留期里没有
“天”或数字，均为失败。打印 ``CHECKLIST: PASS（13/13）`` 或 FAIL。
"""

from __future__ import annotations

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from tracking.events import EVENTS  # noqa: E402

DOC = os.path.join(ROOT, "docs", "COLLECTION-CHECKLIST.md")


def parse_table_rows(path: str) -> list[list[str]]:
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line.startswith("|"):
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) < 5 or cells[0] in ("事件", "---", ""):
                continue
            if set(cells[0]) <= {"-", " "}:
                continue
            rows.append(cells)
    return rows


def main() -> int:
    if not os.path.isfile(DOC):
        print("CHECKLIST: FAIL（文档不存在）")
        return 1
    rows = parse_table_rows(DOC)
    by_name = {r[0]: r for r in rows}
    problems: list[str] = []
    for event in EVENTS:
        row = by_name.get(event["name"])
        if row is None:
            problems.append(f"缺事件 {event['name']}")
            continue
        _name, _label, purpose, retention, _linked = row[:5]
        if not purpose:
            problems.append(f"{event['name']} 用途为空")
        if not re.search(r"\d+\s*天", retention):
            problems.append(f"{event['name']} 保留期未写天数：{retention!r}")
    if problems:
        print("CHECKLIST: FAIL")
        for problem in problems:
            print(f"  {problem}")
        return 1
    print(f"CHECKLIST: PASS（{len(EVENTS)}/{len(EVENTS)} 个事件，用途与保留期齐全）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
