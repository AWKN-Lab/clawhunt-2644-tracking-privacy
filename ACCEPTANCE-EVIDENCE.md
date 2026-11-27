# 验收证据（ClawHunt #2644 · S3-TRK-013）

任务：会员空间平台 · 埋点隐私合规：SDK 敏感值过滤、收集清单与注销处理。
平台验收标准逐字见各测试文件头；本文件只写证据对照，不复述规则。

## 环境

- Python 3.12.3，pytest 9.2.0（运行时只用标准库，无其他依赖）
- 测试与验证均不连真实库、不发网络请求
- 原始日志：`evidence/pytest-20261127.log`、
  `evidence/checks-20261127.log`、
  `evidence/mutation-check-20261127.log`、
  `evidence/selftest-setup-sh-20261127.log`

## AC1：四种敏感格式的虚构值在 SDK 上报前被替换（测试）

- 测试：`tests/test_ac1_filter.py`，8 项，全部通过
  （`21 passed` 的一部分，见 `evidence/pytest-20261127.log`）
- 覆盖：四种格式虚构值经 `TrackingSDK.track` 上报后变占位符、
  15 位证件号、分组银行卡号（空格/短横）、嵌套 props、
  键名兜底（带短横手机号）、非敏感值直通、原对象不改动、
  未注册事件报 ValueError

## AC2：注销任务完成后原始事件中该联系人的 contact_id 全部为空（测试）

- 测试：`tests/test_ac2_deletion.py`，6 项，全部通过
- 覆盖：注销后该联系人原始事件 contact_id 全为空（他人的不动）、
  身份关联 `track_identity_link` 只删该联系人的、汇总表只匿名化
  该联系人的（姓名/手机/邮箱 → `[ANONYMIZED]`，非身份字段保留）、
  操作日志写一条且计数与实测一致（删 2 关联、置空 2 事件、匿名化 1 汇总行）、
  重跑幂等（第二遍三项计数均为 0，仍写日志）、空 contact_id 拒绝

## AC3：依赖清单中不含任何第三方分析 SDK（CI 检查）

- 检查：`scripts/check_dependencies.py` 扫 `requirements.txt`，
  实测 `DEPENDENCY CHECK: PASS`（见 `evidence/checks-20261127.log`）
- 检查：`scripts/check_banned_apis.py` 静态扫描 `src/tracking`，
  实测 `BANNED API CHECK: PASS`
- 测试：`tests/test_ac3_dependencies.py`，4 项，全部通过
  （干净仓两道检查通过；掺入 sensorsdata 的依赖清单失败并点名；
  含 `getDeviceId` 的源码失败并点名）
- CI：`.github/workflows/ci.yml` 在 push/PR 时跑 `bash setup.sh`
  （含这两道检查）

## AC4：收集清单文档存在并列出全部 13 个事件的用途与保留期

- 文档：`docs/COLLECTION-CHECKLIST.md`，13 个事件逐项列出用途与保留期
- 检查：`scripts/validate_checklist.py` 实测
  `CHECKLIST: PASS（13/13 个事件，用途与保留期齐全）`
- 测试：`tests/test_ac4_checklist.py`，3 项，全部通过
  （注册表恰好 13 个事件、每项都有用途与保留期、文档逐项覆盖）

## 变异自证

- `scripts/mutation_check.py` 实测 `MUTATION CHECK: PASS`
  （见 `evidence/mutation-check-20261127.log`）
- A 相：原代码全量 pytest，21 passed，exit 0
- B 相：复制仓里把 `_redact_string` 改成直通不过滤，
  `tests/test_ac1_filter.py` 4 failed, 4 passed in 0.09s，
  变红的 4 条全是值模式断言（含目标信号 `[PHONE]`）；
  键名兜底的 4 条仍通过（符合设计：变异只摘了值模式）
- C 相：原代码重跑全量 pytest，21 passed，exit 0
- `src/tracking/filter.py` 的 SHA256 变异前后一致
  （967cdaf05883f41543a8660a7c41f44447d8748c3248f1343b24543cacc2ec0d）
