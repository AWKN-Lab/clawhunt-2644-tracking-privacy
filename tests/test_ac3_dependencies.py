"""AC3：依赖清单中不含任何第三方分析 SDK（CI 检查）。

逐字 AC 见 ``../ac.txt``（平台实读原样）。CI 检查分两道：
``scripts/check_dependencies.py``（扫 requirements.txt）与 ``scripts/check_banned_apis.py``（静态扫描
src/tracking，禁设备唯一标识接口）。本文件实测两道检查在干净仓上
通过、在掺入违禁项的副本上失败并点名。
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_script(name: str, *args: str, cwd: str = ROOT) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, os.path.join(ROOT, "scripts", name), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


def test_dependency_check_passes_on_clean_repo():
    proc = run_script("check_dependencies.py")
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "DEPENDENCY CHECK: PASS" in proc.stdout


def test_dependency_check_fails_on_banned_sdk():
    with tempfile.TemporaryDirectory(prefix="2644-dep-neg-") as tmp:
        req = os.path.join(tmp, "requirements.txt")
        with open(req, "w", encoding="utf-8") as f:
            f.write("pytest==9.2.0\nsensorsdata==1.0.0\n")
        proc = run_script(
            "check_dependencies.py",
            "--requirements",
            req,
            cwd=tmp,
        )
        assert proc.returncode != 0
        assert "sensorsdata" in proc.stdout.lower()


def test_banned_api_check_passes_on_clean_src():
    proc = run_script("check_banned_apis.py")
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "BANNED API CHECK: PASS" in proc.stdout


def test_banned_api_check_fails_on_banned_call():
    with tempfile.TemporaryDirectory(prefix="2644-api-neg-") as tmp:
        bad = os.path.join(tmp, "sdk_bad.py")
        with open(bad, "w", encoding="utf-8") as f:
            f.write('device_id = wx.getDeviceId()\n')
        proc = run_script("check_banned_apis.py", "--target", tmp, cwd=tmp)
        assert proc.returncode != 0
        assert "getDeviceId" in proc.stdout
