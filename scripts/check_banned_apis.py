#!/usr/bin/env python3
"""静态检查：SDK 源码不得调用任何获取设备唯一标识的接口。

扫描 ``src/tracking`` 下除 ``banned_apis.py``（拒绝名单本身）外的
全部 ``.py`` 文件；出现任一 ``BANNED_DEVICE_ID_APIS`` 标识即失败，
并打印文件与行号。``--target`` 可改扫描目录（测试负例用）。
"""

from __future__ import annotations

import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from tracking.banned_apis import BANNED_DEVICE_ID_APIS  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", default=os.path.join(ROOT, "src", "tracking"))
    args = parser.parse_args()

    hits: list[str] = []
    for dirpath, _dirnames, filenames in os.walk(args.target):
        for filename in sorted(filenames):
            if not filename.endswith(".py"):
                continue
            path = os.path.join(dirpath, filename)
            # 拒绝名单文件本身必须写出这些名字，不扫。
            if os.path.abspath(path) == os.path.abspath(
                os.path.join(ROOT, "src", "tracking", "banned_apis.py")
            ):
                continue
            with open(path, encoding="utf-8") as f:
                for lineno, line in enumerate(f, start=1):
                    for banned in BANNED_DEVICE_ID_APIS:
                        if banned in line:
                            hits.append(f"{path}:{lineno}: {banned}")
    if hits:
        print("BANNED API CHECK: FAIL")
        for hit in hits:
            print(f"  {hit}")
        return 1
    print("BANNED API CHECK: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
