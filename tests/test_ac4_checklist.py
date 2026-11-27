"""AC4：收集清单文档存在并列出全部 13 个事件的用途与保留期。

逐字 AC 见 ``../ac.txt``（平台实读原样）。核对分两层：
注册表本身恰好 13 个事件（每个都有用途与保留期），
``docs/COLLECTION-CHECKLIST.md`` 的表格逐项覆盖这 13 个事件
（``scripts/validate_checklist.py`` 实测）。
"""

from __future__ import annotations

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

from tracking.events import EVENT_NAMES, EVENTS  # noqa: E402


def test_registry_has_exactly_thirteen_events():
    assert len(EVENTS) == 13
    assert len(set(EVENT_NAMES)) == 13


def test_every_event_has_purpose_and_retention():
    for event in EVENTS:
        assert event["purpose"], event["name"]
        assert isinstance(event["retention_days"], int) and event["retention_days"] > 0
        assert isinstance(event["identity_linked"], bool)


def test_checklist_doc_exists_and_covers_all_events():
    doc = os.path.join(ROOT, "docs", "COLLECTION-CHECKLIST.md")
    assert os.path.isfile(doc), "收集清单文档不存在"
    proc = subprocess.run(
        [sys.executable, os.path.join("scripts", "validate_checklist.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "CHECKLIST: PASS" in proc.stdout
    assert "13/13" in proc.stdout
