"""AC1：四种敏感格式的虚构值在 SDK 上报前被替换（测试）。

逐字 AC 见 ``../ac.txt``（平台实读原样）。本文件只测过滤行为：
四种格式各一个虚构值经 ``TrackingSDK.track`` 上报后全部变成占位符，
且原 props 不被改动。
"""

from __future__ import annotations

from tracking.filter import redact_props
from tracking.sdk import TrackingSDK


def test_four_formats_replaced_via_sdk():
    sdk = TrackingSDK()
    record = sdk.track(
        "page_view",
        {
            # 中性键名：只测值模式，不触发键名兜底。
            "field_a": "联系 13800138000",
            "field_b": "证件 110101199001011234",
            "field_c": "邮箱 test@example.com",
            "field_d": "卡号 6222021234567890",
        },
    )
    assert record["props"]["field_a"] == "联系 [PHONE]"
    assert record["props"]["field_b"] == "证件 [ID]"
    assert record["props"]["field_c"] == "邮箱 [EMAIL]"
    assert record["props"]["field_d"] == "卡号 [CARD]"


def test_fifteen_digit_id_replaced():
    assert redact_props({"note": "旧证 110101900101123"}) == {"note": "旧证 [ID]"}


def test_spaced_card_replaced():
    assert redact_props({"note": "卡 6222 0212 3456 7890"}) == {"note": "卡 [CARD]"}
    assert redact_props({"note": "卡 6222-0212-3456-7890"}) == {"note": "卡 [CARD]"}


def test_nested_props_replaced():
    props = {"user": {"phone": "13800138000"}, "tags": ["call 13800138000", "plain"]}
    assert redact_props(props) == {
        "user": {"phone": "[PHONE]"},
        "tags": ["call [PHONE]", "plain"],
    }


def test_sensitive_key_redacts_any_value():
    # 带短横的手机号值模式拦不住，键名兜底拦住。
    assert redact_props({"phone": "138-0013-8000"}) == {"phone": "[PHONE]"}
    assert redact_props({"email": "not-an-email-value"}) == {"email": "[EMAIL]"}
    assert redact_props({"bank_card": 6222021234567890}) == {"bank_card": "[CARD]"}


def test_non_sensitive_values_pass_through():
    props = {"space_name": "虚构空间 A", "city": "虚构市", "count": 3, "ratio": 0.5}
    assert redact_props(props) == props


def test_original_props_not_mutated():
    props = {"note": "联系 13800138000"}
    redact_props(props)
    assert props == {"note": "联系 13800138000"}


def test_unknown_event_rejected():
    sdk = TrackingSDK()
    try:
        sdk.track("not_a_real_event", {})
    except ValueError as exc:
        assert "未知埋点事件" in str(exc)
    else:
        raise AssertionError("未注册事件应报 ValueError")
