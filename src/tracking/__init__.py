"""埋点隐私合规 SDK 样品（ClawHunt #2644 · S3-TRK-013）。

只用 Python 标准库；不连真实库、不发网络请求、不接任何第三方分析 SDK。
"""

from .deletion import run_deletion_task
from .events import EVENT_NAMES, EVENTS, get_event
from .filter import redact_props
from .sdk import TrackingSDK

__all__ = [
    "EVENT_NAMES",
    "EVENTS",
    "TrackingSDK",
    "get_event",
    "redact_props",
    "run_deletion_task",
]
