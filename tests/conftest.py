"""pytest 配置：仓根进 sys.path，src/tracking 可直接 import。

虚构数据说明：手机号 13800138000、证件号 110101199001011234 /
110101900101123、邮箱 test@example.com、银行卡号 6222021234567890
均为虚构测试值，不含任何真实个人信息。
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

# 虚构联系人 ID（测试夹具专用）。
CONTACT_A = "contact-fictional-001"
CONTACT_B = "contact-fictional-002"
