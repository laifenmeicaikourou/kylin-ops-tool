# -*- coding: utf-8 -*-
"""麒麟运维工具 - 授权信息模块（逻辑层）。

子功能：
1. 序列号/激活码查看（/etc/.kyinfo）
2. 激活状态核对（kylin_activation_check）
3. 服务周期/到期信息（kylin-verify、/etc/.kyinfo 的 term 字段）
4. 注册码查看（kylin_gen_register，需提权）
5. 激活疑难排查（二维码不显示、文件检测失败 /etc/.kyhwid）

设计原则：
- 查询类为只读；注册码查看与疑难排查涉及提权/改动，按白名单 + 二次确认执行。

注意：本文件须兼容 Python 3.8。
"""

import os
import re

from app.utils.runner import run, run_readonly
from app.utils.privilege import register_privileged_command, run_privileged

# 注册本模块需提权执行的命令
register_privileged_command("kylin_gen_register")

# 授权相关文件
KYINFO_PATH = "/etc/.kyinfo"
KYHWID_PATH = "/etc/.kyhwid"


# ---------------------------------------------------------------------------
# 1. 序列号 / 激活信息（/etc/.kyinfo）
# ---------------------------------------------------------------------------

def _parse_kyinfo():
    """解析 /etc/.kyinfo，返回各字段。

    /etc/.kyinfo 是 ini 风格文件，关键段：
      [dist]         系统版本信息
      [servicekey]   key=序列号
      [os]           term=服务周期到期日
    """
    data = {
        "dist": {},
        "servicekey": {},
        "os": {},
        "raw": "",
    }
    if not os.path.exists(KYINFO_PATH):
        data["error"] = "授权文件不存在：{}".format(KYINFO_PATH)
        return data

    try:
        with open(KYINFO_PATH, "r", encoding="utf-8", errors="replace") as f:
            raw = f.read()
    except OSError as exc:
        data["error"] = "读取授权文件失败：{}".format(exc)
        return data

    data["raw"] = raw
    current_section = None
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            current_section = line[1:-1]
            continue
        if "=" in line and current_section:
            key, _, value = line.partition("=")
            if current_section in data:
                data[current_section][key.strip()] = value.strip()
    return data


def get_serial_info():
    """获取序列号与服务周期信息。

    返回：
        dict，含 {serial, term, dist_name, milestone, arch}
    """
    data = _parse_kyinfo()
    if "error" in data:
        return {"error": data["error"]}

    servicekey = data.get("servicekey", {})
    os_info = data.get("os", {})
    dist = data.get("dist", {})

    return {
        "serial": servicekey.get("key", ""),
        "term": os_info.get("term", ""),
        "dist_name": dist.get("name", ""),
        "milestone": dist.get("milestone", ""),
        "arch": dist.get("arch", ""),
    }


# ---------------------------------------------------------------------------
# 2. 激活状态核对
# ---------------------------------------------------------------------------

def get_activation_status():
    """获取激活状态（kylin_activation_check）。

    返回：
        dict，含 {activated: bool, message: str, raw: str}
    """
    result = run_readonly(["kylin_activation_check"])
    # 注意：kylin_activation_check 把信息输出到 stderr，用 output 合并读取
    raw = result.output
    # 兼容"未激活"与"未被激活"两种表述
    activated = not ("未激活" in raw or "未被激活" in raw)
    return {
        "activated": activated,
        "message": raw,
        "raw": raw,
    }


# ---------------------------------------------------------------------------
# 3. 服务周期 / 到期信息
# ---------------------------------------------------------------------------

def get_service_period():
    """获取服务周期与到期时间（kylin-verify）。

    返回：
        dict，含 {expired: bool, message: str}
    """
    result = run_readonly(["kylin-verify"])
    raw = result.output
    # kylin-verify 输出示例："您的服务周期已到！您的服务周期截至:2026-07-29,SN:0662024"
    expired = "已到" in raw or "已到期" in raw
    # 提取到期日期
    m = re.search(r"(\d{4}-\d{2}-\d{2})", raw)
    term = m.group(1) if m else ""
    return {"expired": expired, "term": term, "message": raw}


def check_expiry_warning():
    """检查是否临近到期（结合 /etc/.kyinfo 的 term 与当前日期）。

    返回：
        dict，含 {days_left: int|None, warning: bool, message: str}
    """
    info = get_serial_info()
    if "error" in info:
        return {"days_left": None, "warning": False, "message": info["error"]}

    term = info.get("term", "")
    if not term:
        return {"days_left": None, "warning": False, "message": "未获取到服务周期"}

    try:
        import datetime
        term_date = datetime.datetime.strptime(term, "%Y-%m-%d").date()
        today = datetime.date.today()
        days_left = (term_date - today).days
    except ValueError:
        return {"days_left": None, "warning": False, "message": "到期日期格式异常"}

    warning = days_left <= 30  # 30 天内到期则提醒
    return {
        "days_left": days_left,
        "warning": warning,
        "message": "距离服务周期结束还有 {} 天".format(days_left),
    }


# ---------------------------------------------------------------------------
# 4. 注册码查看（需提权）
# ---------------------------------------------------------------------------

def get_register_code():
    """获取注册码（kylin_gen_register，需提权）。"""
    return run_privileged(["kylin_gen_register"], timeout=30)


# ---------------------------------------------------------------------------
# 5. 激活疑难排查
# ---------------------------------------------------------------------------

def check_activation_issues():
    """排查激活常见问题（只读检测）。

    返回：
        list[dict]，每项含 {issue: str, exists: bool, detail: str}
    """
    issues = []

    # /etc/.kyhwid 残留（文件检测失败常见原因）
    hwid_exists = os.path.exists(KYHWID_PATH)
    hwid_size = os.path.getsize(KYHWID_PATH) if hwid_exists else 0
    issues.append({
        "issue": "硬件指纹文件残留",
        "exists": hwid_exists,
        "detail": "{} 存在（{} 字节），可能导致文件检测失败".format(
            KYHWID_PATH, hwid_size) if hwid_exists else "无残留",
    })

    # 授权文件是否存在
    issues.append({
        "issue": "授权文件",
        "exists": os.path.exists(KYINFO_PATH),
        "detail": KYINFO_PATH,
    })

    return issues
