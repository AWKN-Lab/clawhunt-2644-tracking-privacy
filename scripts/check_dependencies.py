#!/usr/bin/env python3
"""CI 检查：依赖清单中不含任何第三方分析 SDK。

扫描 ``requirements.txt``（可由 ``--requirements`` 改路径），出现任一
拒绝名单子串（不区分大小写）即失败，并点名。拒绝名单见
``BANNED_SDKS``。``DEPENDENCIES.md`` 是文字说明（含拒绝名单本身），
不在扫描范围内，只扫机器可读的依赖清单。
"""

from __future__ import annotations

import argparse
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BANNED_SDKS = [
    "sensorsdata",
    "growingio",
    "umeng",
    "talkingdata",
    "firebase-analytics",
    "mixpanel",
    "amplitude",
    "appsflyer",
    "bugly",
    "神策",
    "友盟",
]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--requirements", default=os.path.join(ROOT, "requirements.txt"))
    args = parser.parse_args()

    hits: list[str] = []
    path = args.requirements
    if not os.path.isfile(path):
        print(f"DEPENDENCY CHECK: FAIL（缺文件 {path}）")
        return 1
    with open(path, encoding="utf-8") as f:
        text = f.read()
    lowered = text.lower()
    for banned in BANNED_SDKS:
        if banned.lower() in lowered:
            hits.append(f"{path}: {banned}")
    if hits:
        print("DEPENDENCY CHECK: FAIL")
        for hit in hits:
            print(f"  {hit}")
        return 1
    print("DEPENDENCY CHECK: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
