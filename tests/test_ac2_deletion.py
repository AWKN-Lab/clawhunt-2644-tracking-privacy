"""AC2：注销任务完成后原始事件中该联系人的 contact_id 全部为空（测试）。

逐字 AC 见 ``../ac.txt``（平台实读原样）。本文件另测任务的其余三步：
身份关联删除、汇总表匿名化、操作日志写入，以及重跑幂等。
"""

from __future__ import annotations

from conftest import CONTACT_A, CONTACT_B
from tracking.deletion import ANONYMIZED, run_deletion_task


def make_store():
    return {
        "identity_links": [
            {"contact_id": CONTACT_A, "identity_type": "wechat_unionid"},
            {"contact_id": CONTACT_A, "identity_type": "wechat_openid"},
            {"contact_id": CONTACT_B, "identity_type": "wechat_unionid"},
        ],
        "raw_events": [
            {"event": "page_view", "contact_id": CONTACT_A},
            {"event": "login", "contact_id": CONTACT_A},
            {"event": "page_view", "contact_id": CONTACT_B},
            {"event": "page_view", "contact_id": None},
        ],
        "aggregates": [
            {
                "contact_id": CONTACT_A,
                "member_name": "虚构会员甲",
                "phone": "13800138000",
                "email": "test@example.com",
                "visit_count": 5,
            },
            {
                "contact_id": CONTACT_B,
                "member_name": "虚构会员乙",
                "phone": "13900139000",
                "email": "other@example.com",
                "visit_count": 2,
            },
        ],
        "op_logs": [],
    }


def test_deletion_nulls_all_contact_events():
    store = make_store()
    summary = run_deletion_task(CONTACT_A, store)
    assert summary["nulled_events"] == 2
    assert summary["deleted_links"] == 2
    assert summary["anonymized_aggregates"] == 1
    # 该联系人的原始事件 contact_id 全部为空，他人事件不受影响。
    assert [e["contact_id"] for e in store["raw_events"]] == [
        None,
        None,
        CONTACT_B,
        None,
    ]


def test_identity_links_deleted_only_for_contact():
    store = make_store()
    run_deletion_task(CONTACT_A, store)
    assert store["identity_links"] == [
        {"contact_id": CONTACT_B, "identity_type": "wechat_unionid"},
    ]


def test_aggregates_anonymized_only_for_contact():
    store = make_store()
    run_deletion_task(CONTACT_A, store)
    row_a, row_b = store["aggregates"]
    assert row_a["contact_id"] is None
    assert row_a["member_name"] == ANONYMIZED
    assert row_a["phone"] == ANONYMIZED
    assert row_a["email"] == ANONYMIZED
    assert row_a["visit_count"] == 5  # 非身份字段保留。
    assert row_b["contact_id"] == CONTACT_B
    assert row_b["member_name"] == "虚构会员乙"


def test_op_log_written_with_counts():
    store = make_store()
    run_deletion_task(CONTACT_A, store)
    assert len(store["op_logs"]) == 1
    log = store["op_logs"][0]
    assert log["action"] == "contact_deletion"
    assert log["contact_id"] == CONTACT_A
    assert log["deleted_links"] == 2
    assert log["nulled_events"] == 2
    assert log["anonymized_aggregates"] == 1
    assert log["at"]


def test_deletion_is_idempotent():
    store = make_store()
    run_deletion_task(CONTACT_A, store)
    second = run_deletion_task(CONTACT_A, store)
    assert second == {
        "contact_id": CONTACT_A,
        "deleted_links": 0,
        "nulled_events": 0,
        "anonymized_aggregates": 0,
        "at": second["at"],
    }
    assert len(store["op_logs"]) == 2  # 第二遍仍写日志，计数为 0。


def test_empty_contact_id_rejected():
    store = make_store()
    try:
        run_deletion_task("", store)
    except ValueError as exc:
        assert "contact_id 不能为空" in str(exc)
    else:
        raise AssertionError("空 contact_id 应报 ValueError")
