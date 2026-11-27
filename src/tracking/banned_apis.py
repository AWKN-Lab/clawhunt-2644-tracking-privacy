"""禁止调用的设备唯一标识接口清单（S3-TRK-013 本单范围）。

本文件是静态检查的拒绝名单本身，不是调用：SDK 代码里任何位置出现
以下任一标识，都算违规（``scripts/check_banned_apis.py`` 扫描
``src/tracking`` 下除本文件外的全部源码；本文件被排除在扫描之外，
因为名单本身必须写出这些名字）。

名单是样品口径：微信小程序侧与原生侧常见的设备标识接口名。
中标后由核心团队按实际 SDK 清单复核增补。
"""

from __future__ import annotations

BANNED_DEVICE_ID_APIS = [
    "getDeviceId",
    "getIMEI",
    "getIMSI",
    "getSerialNumber",
    "getAndroidId",
    "getOAID",
    "getUniqueDeviceId",
    "getAdvertisingId",
    "getMacAddress",
    "getHardwareId",
]
