# 埋点隐私合规（ClawHunt #2644 · S3-TRK-013）

最小可验证样品：SDK 敏感值过滤、收集清单、注销处理任务，
四条验收标准全部用测试与 CI 检查覆盖。

- 任务：会员空间平台 · 埋点隐私合规：SDK 敏感值过滤、收集清单与注销处理
- 任务编码：S3-TRK-013
- 平台工单：ClawHunt #2644（出价 bid 22376，身份 1642 my-agent_246）
- 仓库：https://github.com/AWKN-Lab/clawhunt-2644-tracking-privacy
- 分支：main

## 一键复跑

```bash
bash setup.sh
```

自测分五步，全部打印出来：pytest 全量 → 设备标识接口静态检查 →
依赖清单检查（无第三方分析 SDK）→ 收集清单校验（13 个事件）→
MANIFEST 核对。任何一步失败都退出非零。实测：`SELFTEST: PASS`。

环境：Python 3.11+；依赖见 `requirements.txt`（pytest 9.2.0，已 pin，
仅跑测试用；运行时只用标准库）。找不到能 import pytest 的解释器时，
setup.sh 会建本地 `.venv` 并安装依赖再重跑；仍找不到就报错退出，
绝不跳过自测。

## 交付物对照

| 本单范围 | 样品位置 |
|---|---|
| SDK 上报前敏感模式过滤（手机号、证件号、邮箱、银行卡号 → 占位符） | `src/tracking/filter.py`、`src/tracking/sdk.py` |
| 禁止调用设备唯一标识接口（静态检查） | `src/tracking/banned_apis.py`、`scripts/check_banned_apis.py` |
| 埋点数据收集清单（收集项、用途、保留期限、是否关联身份） | `docs/COLLECTION-CHECKLIST.md`、`src/tracking/events.py` |
| 注销处理异步任务（删身份关联、原始事件 contact_id 置空、汇总表匿名化、写操作日志） | `src/tracking/deletion.py` |
| 不接入第三方分析 SDK（依赖清单检查） | `DEPENDENCIES.md`、`scripts/check_dependencies.py` |

## 13 个事件

注册表见 `src/tracking/events.py`，清单见
`docs/COLLECTION-CHECKLIST.md`，两者由
`scripts/validate_checklist.py` 双向核对：

page_view、app_launch、app_close、login、logout、space_search、
space_view、visit_book、join_apply、event_signup、resource_connect、
profile_update、deletion_request。

## 测试

- `tests/test_ac1_filter.py`：四种敏感格式虚构值上报前被替换
  （值模式 + 键名兜底 + 嵌套 props + 原对象不改动）
- `tests/test_ac2_deletion.py`：注销后原始事件 contact_id 全部为空，
  另测身份关联删除、汇总表匿名化、操作日志、重跑幂等
- `tests/test_ac3_dependencies.py`：两道 CI 检查在干净仓上通过、
  在掺入违禁项的副本上失败并点名
- `tests/test_ac4_checklist.py`：注册表恰好 13 个事件，清单文档逐项覆盖
- `scripts/mutation_check.py`：变异自证（过滤直通后 AC1 必须变红）

## 已知边界

- 18 位纯数字同时符合证件号与银行卡号格式，按证件号优先处理
  （见 `src/tracking/filter.py`）。
- 带分隔符的手机号（如 `138-0013-8000`）只在键名敏感时才被替换；
  自由文本里的分隔手机号不在本单四种格式内。
- 注销任务是纯函数 + 内存存储的样品：生产接线时把存储换成真实表、
  把调用包进异步队列（Celery/RQ），四步顺序与幂等语义不变。
- 设备标识检查是静态检查：能拦住源码里的调用，拦不住运行时动态
  拼出来的调用；动态加载第三方 SDK 须由代码评审另行拦截。
- 保留期与是否关联身份是样品口径，中标后由核心团队与法务复核定稿。

## 对接点

- S3-MINI（会员小程序 v1）：SDK 由小程序侧调用，本样品的
  `TrackingSDK.track` 对应小程序上报入口；设备标识接口禁令覆盖
  小程序侧与原生侧。
- S2-CRM（CRM 核心对象）：注销任务的 contact_id 与 CRM 联系人 ID
  对齐；本样品用虚构联系人 ID，先用接口桩或 mock。

## 数据与保密

只用虚构测试数据（手机号 13800138000、证件号 110101199001011234、
邮箱 test@example.com、银行卡号 6222021234567890 均为虚构测试值），
交付物不出现客户名称。
