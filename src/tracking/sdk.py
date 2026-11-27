"""埋点 SDK（S3-TRK-013 本单范围）：上报前过滤 + 事件注册校验。

``TrackingSDK.track`` 只做两件事：事件名必须在 13 个注册事件内，
props 上报前过 ``redact_props``。本样品把上报结果写进内存 outbox，
不发网络请求；生产接线时由核心团队把 outbox 换成真实上报通道，
过滤调用点不变。
"""

from __future__ import annotations

from .events import EVENT_NAMES
from .filter import redact_props


class TrackingSDK:
    """最小埋点 SDK：校验事件名，上报前过滤 props。"""

    def __init__(self) -> None:
        self.outbox: list[dict] = []

    def track(self, event: str, props: dict | None = None, contact_id: str | None = None) -> dict:
        if event not in EVENT_NAMES:
            raise ValueError(f"未知埋点事件: {event}")
        record = {
            "event": event,
            "props": redact_props(props or {}),
            "contact_id": contact_id,
        }
        self.outbox.append(record)
        return record
