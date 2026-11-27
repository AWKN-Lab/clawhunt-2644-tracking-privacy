"""埋点事件注册表（S3-TRK-013）：全部 13 个事件。

本表是收集清单的唯一来源：``docs/COLLECTION-CHECKLIST.md`` 的表格
与本表逐项一致（``scripts/validate_checklist.py`` 双向核对）。
保留期与是否关联身份是样品口径，中标后由核心团队与法务复核定稿。

事件名、用途、保留期均为虚构的样品定义，不含任何真实业务数据。
"""

from __future__ import annotations

EVENTS = [
    {
        "name": "page_view",
        "label": "页面浏览",
        "purpose": "统计页面访问量与访问路径，优化小程序导航",
        "retention_days": 90,
        "identity_linked": False,
    },
    {
        "name": "app_launch",
        "label": "小程序启动",
        "purpose": "统计启动次数与版本分布，定位低版本兼容问题",
        "retention_days": 90,
        "identity_linked": False,
    },
    {
        "name": "app_close",
        "label": "小程序退出",
        "purpose": "统计单次使用时长，评估功能停留",
        "retention_days": 90,
        "identity_linked": False,
    },
    {
        "name": "login",
        "label": "会员登录",
        "purpose": "统计登录成功率，排查登录异常",
        "retention_days": 180,
        "identity_linked": True,
    },
    {
        "name": "logout",
        "label": "会员退出登录",
        "purpose": "登录态审计，核对异常登出",
        "retention_days": 180,
        "identity_linked": True,
    },
    {
        "name": "space_search",
        "label": "空间搜索",
        "purpose": "统计搜索热词与无结果查询，改进空间检索",
        "retention_days": 90,
        "identity_linked": False,
    },
    {
        "name": "space_view",
        "label": "空间详情查看",
        "purpose": "统计空间受欢迎程度，辅助招商排期",
        "retention_days": 180,
        "identity_linked": False,
    },
    {
        "name": "visit_book",
        "label": "参观预约提交",
        "purpose": "统计预约转化漏斗，跟进到访",
        "retention_days": 365,
        "identity_linked": True,
    },
    {
        "name": "join_apply",
        "label": "入会申请提交",
        "purpose": "统计入会转化漏斗，跟进入会审批",
        "retention_days": 365,
        "identity_linked": True,
    },
    {
        "name": "event_signup",
        "label": "活动报名",
        "purpose": "统计活动参与人数与报名渠道",
        "retention_days": 365,
        "identity_linked": True,
    },
    {
        "name": "resource_connect",
        "label": "资源对接发起",
        "purpose": "统计资源对接撮合效果",
        "retention_days": 365,
        "identity_linked": True,
    },
    {
        "name": "profile_update",
        "label": "资料更新",
        "purpose": "审计资料完整度，排查异常修改",
        "retention_days": 180,
        "identity_linked": True,
    },
    {
        "name": "deletion_request",
        "label": "注销申请提交",
        "purpose": "受理注销申请审计，核对注销处理闭环",
        "retention_days": 365,
        "identity_linked": True,
    },
]

EVENT_NAMES = [e["name"] for e in EVENTS]


def get_event(name: str) -> dict:
    """按事件名取注册项；未注册报 ValueError。"""
    for event in EVENTS:
        if event["name"] == name:
            return event
    raise ValueError(f"未知埋点事件: {name}")
