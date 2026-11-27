"""注销处理异步任务（S3-TRK-013 本单范围）。

会员在「我的」中申请注销后，任务按顺序做四件事：

1. 删除其 ``track_identity_link``（身份关联记录）；
2. 把原始事件中该联系人的 ``contact_id`` 全部置空；
3. 把汇总表中该联系人的记录匿名化（``contact_id`` 置空，
   姓名/手机/邮箱字段替换为 ``[ANONYMIZED]``）；
4. 完成后写一条操作日志。

本样品用内存 dict 当存储（``identity_links`` / ``raw_events`` /
``aggregates`` / ``op_logs`` 四个 list），任务本身是纯函数；
生产接线时把存储换成真实表、把调用包进异步队列（Celery/RQ），
四步顺序与幂等语义不变。任务可重跑：第二遍找不到可删、可置空、
可匿名化的记录时，三项计数均为 0，仍写一条日志（见测试）。
"""

from __future__ import annotations

from datetime import datetime, timezone

ANONYMIZED = "[ANONYMIZED]"

# 汇总表里属于个人身份的字段，匿名化时一律替换。
IDENTITY_FIELDS = ("member_name", "phone", "email")


def run_deletion_task(contact_id: str, store: dict) -> dict:
    """执行一次注销处理，返回四项计数；全程改传入的 store。"""
    if not contact_id:
        raise ValueError("contact_id 不能为空")

    links = store["identity_links"]
    deleted_links = 0
    kept_links = []
    for link in links:
        if link.get("contact_id") == contact_id:
            deleted_links += 1
        else:
            kept_links.append(link)
    store["identity_links"] = kept_links

    nulled_events = 0
    for event in store["raw_events"]:
        if event.get("contact_id") == contact_id:
            event["contact_id"] = None
            nulled_events += 1

    anonymized_aggregates = 0
    for row in store["aggregates"]:
        if row.get("contact_id") == contact_id:
            row["contact_id"] = None
            for field in IDENTITY_FIELDS:
                if field in row:
                    row[field] = ANONYMIZED
            anonymized_aggregates += 1

    summary = {
        "contact_id": contact_id,
        "deleted_links": deleted_links,
        "nulled_events": nulled_events,
        "anonymized_aggregates": anonymized_aggregates,
        "at": datetime.now(timezone.utc).isoformat(),
    }
    store["op_logs"].append(
        {
            "action": "contact_deletion",
            "contact_id": contact_id,
            "deleted_links": deleted_links,
            "nulled_events": nulled_events,
            "anonymized_aggregates": anonymized_aggregates,
            "at": summary["at"],
        }
    )
    return summary
