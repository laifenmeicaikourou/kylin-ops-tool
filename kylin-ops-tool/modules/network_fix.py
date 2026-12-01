# -*- coding: utf-8 -*-
"""麒麟运维工具 - 网络修复模块（逻辑层）。

子功能：
1. 外网/内网连通检测（ping 公网 IP、内网网关）
2. DNS 检测与修复（设置公共 DNS）
3. WiFi 诊断（无线连接状态）
4. 网络重置（重启 NetworkManager）
5. ping 工具（手动输入地址测试）

注意：本文件须兼容 Python 3.8。
"""

from app.utils.runner import run, run_readonly
from app.utils.privilege import register_privileged_command, run_privileged

# 注册本模块需提权执行的命令
register_privileged_command("systemctl")
register_privileged_command("resolvectl")

# 公共 DNS
PUBLIC_DNS = ["223.5.5.5", "114.114.114.114"]
# 公网测试 IP（阿里 DNS）
PUBLIC_TEST_IP = "223.5.5.5"


# ---------------------------------------------------------------------------
# 1. 连通检测
# ---------------------------------------------------------------------------

def _get_gateway():
    """获取默认网关 IP。"""
    result = run_readonly(["ip", "route"])
    for line in result.stdout.splitlines():
        if line.startswith("default") and "via" in line:
            parts = line.split()
            idx = parts.index("via") + 1 if "via" in parts else -1
            if idx > 0 and idx < len(parts):
                return parts[idx]
    return ""


def _ping(host, count=4, timeout_sec=2):
    """ping 指定主机，返回 (ok, summary)。"""
    result = run(["ping", "-c", str(count), "-W", str(timeout_sec), host],
                 timeout=(count * timeout_sec + 5))
    ok = result.ok
    summary = result.output
    return ok, summary


def check_connectivity():
    """检测外网与内网连通性。

    返回：
        dict，含 {public_ok, public_msg, gateway, gateway_ok, gateway_msg}
    """
    # 外网
    public_ok, public_msg = _ping(PUBLIC_TEST_IP, count=3, timeout_sec=2)

    # 内网网关
    gateway = _get_gateway()
    gateway_ok = False
    gateway_msg = "未检测到默认网关"
    if gateway:
        gateway_ok, gateway_msg = _ping(gateway, count=3, timeout_sec=2)

    return {
        "public_ok": public_ok,
        "public_msg": public_msg,
        "gateway": gateway,
        "gateway_ok": gateway_ok,
        "gateway_msg": gateway_msg,
    }


# ---------------------------------------------------------------------------
# 2. DNS 检测与修复
# ---------------------------------------------------------------------------

def check_dns():
    """检测当前 DNS 配置（读 /etc/resolv.conf）。

    返回：
        dict，含 {dns_servers: list[str], raw: str}
    """
    result = run_readonly(["cat", "/etc/resolv.conf"])
    servers = []
    for line in result.stdout.splitlines():
        line = line.strip()
        if line.startswith("nameserver"):
            parts = line.split()
            if len(parts) >= 2:
                servers.append(parts[1])
    return {"dns_servers": servers, "raw": result.stdout}


def fix_dns():
    """设置公共 DNS（223.5.5.5 / 114.114.114.114），提权。

    返回：
        CommandResult
    """
    # 优先用 resolvectl 设置（systemd-resolved 环境）
    # 找到主网卡
    result = run_readonly(["ip", "-br", "addr"])
    interface = ""
    for line in result.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[1].startswith("UP") is False:
            continue
        # 取第一个有 UP 状态的网卡
        if len(parts) >= 2 and parts[0] not in ("lo",):
            interface = parts[0]
            break

    if not interface:
        interface = "eth0"

    return run_privileged(
        ["resolvectl", "dns", interface] + PUBLIC_DNS, timeout=60)


# ---------------------------------------------------------------------------
# 3. WiFi 诊断
# ---------------------------------------------------------------------------

def check_wifi():
    """检查无线连接状态（nmcli device status）。

    返回：
        dict，含 {wifi_connected: bool, raw: str}
    """
    result = run_readonly(["nmcli", "device", "status"])
    raw = result.output
    wifi_connected = False
    for line in raw.splitlines():
        if "wifi" in line.lower():
            # 兼容中文"已连接"与英文"connected"
            if "已连接" in line or "connected" in line.lower():
                wifi_connected = True
            break
    return {"wifi_connected": wifi_connected, "raw": raw}


# ---------------------------------------------------------------------------
# 4. 网络重置
# ---------------------------------------------------------------------------

def reset_network():
    """重启 NetworkManager（提权）。"""
    return run_privileged(["systemctl", "restart", "NetworkManager"], timeout=60)


# ---------------------------------------------------------------------------
# 5. ping 工具
# ---------------------------------------------------------------------------

def ping_test(host, count=4):
    """手动 ping 指定地址。

    返回：
        (ok, output)
    """
    # 简单校验，避免命令注入
    if not host or any(c in host for c in ";&|$`<>"):
        return False, "无效的地址"
    return _ping(host, count=count, timeout_sec=2)
