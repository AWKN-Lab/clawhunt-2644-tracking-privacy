# 依赖清单（ClawHunt #2644 · S3-TRK-013）

本单不接入任何第三方分析 SDK。运行时依赖：无（只用 Python 标准库）。
开发/测试依赖：pytest（见 `requirements.txt`，仅跑测试用）。

CI 检查 `scripts/check_dependencies.py` 扫描 `requirements.txt`（机器可读
的依赖清单），出现以下任一第三方分析 SDK 名字即失败：
神策（SensorsData）、GrowingIO、友盟（Umeng）、TalkingData、
Firebase Analytics、Mixpanel、Amplitude、AppsFlyer、Bugly。
本文件是文字说明，不在扫描范围内。

小程序侧同样不接第三方分析 SDK：小程序 SDK 只有本仓
`src/tracking` 的过滤与上报逻辑，不含第三方埋点包。
