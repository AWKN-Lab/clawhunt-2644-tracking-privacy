"""SDK 上报前敏感值过滤（S3-TRK-013 本单范围）。

上报前对 props 的值做敏感模式过滤，四种格式一律替换为占位符：

- 手机号（11 位，以 1[3-9] 开头）→ ``[PHONE]``
- 证件号（18 位：17 位数字 + 数字/X；15 位纯数字）→ ``[ID]``
- 邮箱 → ``[EMAIL]``
- 银行卡号（16–19 位纯数字；或 4-4-4-4 分组，空格/短横分隔）→ ``[CARD]``

另有键名兜底：键名含 phone/mobile/tel、id_card/idcard、email、
bank_card/card_no 等敏感词时，无论值长什么样都直接替换为对应占位符
（例如带短横的手机号 ``138-0013-8000``，值模式拦不住，键名能拦住）。

已知边界（已写进 README）：18 位纯数字同时符合证件号与银行卡号格式，
按证件号优先处理；带分隔符的手机号只在键名敏感时才被替换；过滤只看
props 的值，不改事件名与 contact_id（注销由 deletion 模块处理）。
"""

from __future__ import annotations

import re

# 值模式：顺序即优先级。分组卡号先于纯数字卡号；证件号先于银行卡号。
CARD_SPACED_RE = re.compile(r"(?<!\d)(?:\d{4}[ -]){3}\d{4}(?!\d)")
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
ID18_RE = re.compile(r"(?<!\d)\d{17}[\dXx](?!\d)")
ID15_RE = re.compile(r"(?<!\d)\d{15}(?!\d)")
PHONE_RE = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")
CARD_PLAIN_RE = re.compile(r"(?<!\d)\d{16,19}(?!\d)")

# 键名含以下子串（小写）即视为敏感键。键名兜底先于值模式生效。
SENSITIVE_KEY_MARKERS = {
    "phone": "[PHONE]",
    "mobile": "[PHONE]",
    "tel": "[PHONE]",
    "id_card": "[ID]",
    "idcard": "[ID]",
    "id_number": "[ID]",
    "identity": "[ID]",
    "email": "[EMAIL]",
    "mail": "[EMAIL]",
    "bank_card": "[CARD]",
    "bankcard": "[CARD]",
    "card_no": "[CARD]",
    "card_number": "[CARD]",
}


def _sensitive_placeholder(key: str) -> str | None:
    lowered = key.lower()
    for marker, placeholder in SENSITIVE_KEY_MARKERS.items():
        if marker in lowered:
            return placeholder
    return None


def _redact_string(value: str) -> str:
    value = CARD_SPACED_RE.sub("[CARD]", value)
    value = EMAIL_RE.sub("[EMAIL]", value)
    value = ID18_RE.sub("[ID]", value)
    value = ID15_RE.sub("[ID]", value)
    value = PHONE_RE.sub("[PHONE]", value)
    value = CARD_PLAIN_RE.sub("[CARD]", value)
    return value


def _redact_value(value, key: str | None = None):
    if key is not None:
        placeholder = _sensitive_placeholder(key)
        if placeholder is not None:
            return placeholder
    if isinstance(value, str):
        return _redact_string(value)
    if isinstance(value, dict):
        return {k: _redact_value(v, key=k) for k, v in value.items()}
    if isinstance(value, list):
        return [_redact_value(v) for v in value]
    if isinstance(value, tuple):
        return tuple(_redact_value(v) for v in value)
    return value


def redact_props(props: dict) -> dict:
    """上报前过滤一份 props（不改原对象，返回新 dict）。"""
    if not isinstance(props, dict):
        raise TypeError("props 必须是 dict")
    return {k: _redact_value(v, key=k) for k, v in props.items()}
