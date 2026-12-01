# -*- coding: utf-8 -*-
"""麒麟运维工具 - 日志与巡检模块（逻辑层）。

子功能：
1. 一键体检（串行扫描系统健康）
2. 系统/硬件信息收集
3. 日志抓取（系统日志、内核日志、更新日志）
4. 导出诊断包（打包信息 + 日志为 tar.gz）

注意：本文件须兼容 Python 3.8。
"""

import os
import time

from app.utils.runner import run, run_readonly


# ---------------------------------------------------------------------------
# 1. 一键体检
# ---------------------------------------------------------------------------

def run_health_check():
    """串行扫描系统健康，返回 [(项目, 是否正常, 详情), ...]。

    复用各模块的只读检测，汇总成一次巡检结果。
    """
    results = []

    # 磁盘占用（根分区）
    try:
        from modules import system_info as si
        disks = si.get_disk_usage()
        root = next((d for d in disks if d["mount"] == "/"), None)
        if root:
            results.append(("磁盘占用", True, "根分区 {}（占用 {}）".format(
                root["size"], root["percent"])))
        else:
            results.append(("磁盘占用", False, "未检测到根分区"))
    except Exception as exc:
        results.append(("磁盘占用", False, str(exc)))

    # 内存
    try:
        from modules import system_info as si
        mem = si.get_memory_usage()
        if mem:
            results.append(("内存", True, "总计 {}，可用 {}".format(
                mem.get("total", "—"), mem.get("available", "—"))))
        else:
            results.append(("内存", False, "获取失败"))
    except Exception as exc:
        results.append(("内存", False, str(exc)))

    # 授权状态
    try:
        from modules import license_info as li
        status = li.get_activation_status()
        if status.get("activated"):
            results.append(("授权状态", True, "已激活"))
        else:
            results.append(("授权状态", False, "未激活"))
    except Exception as exc:
        results.append(("授权状态", False, str(exc)))

    # 软件包状态
    try:
        from modules import package_fix as pf
        broken = pf.check_dpkg_broken()
        lock = pf.check_lock()
        if broken["broken"]:
            results.append(("软件包", False, "dpkg 存在 {} 项中断".format(
                len(broken["details"]))))
        elif lock["locked"]:
            results.append(("软件包", False, "存在锁占用"))
        else:
            results.append(("软件包", True, "依赖与锁均正常"))
    except Exception as exc:
        results.append(("软件包", False, str(exc)))

    return results


# ---------------------------------------------------------------------------
# 2. 系统/硬件信息收集
# ---------------------------------------------------------------------------

def collect_system_info():
    """收集系统信息，返回 dict。

    含：系统版本、CPU、内存、磁盘、网卡。
    """
    info = {}

    # 系统版本
    try:
        from modules import license_info as li
        serial = li.get_serial_info()
        info["系统版本"] = "{} {}".format(
            serial.get("dist_name", "—"), serial.get("milestone", "")).strip()
        info["架构"] = serial.get("arch", "—")
    except Exception:
        info["系统版本"] = "获取失败"

    # CPU
    try:
        from modules import system_info as si
        cpu = si.get_cpu_info()
        if cpu:
            info["CPU"] = "{}（{} 核）".format(
                cpu.get("model", "—"), cpu.get("cores", "—"))
    except Exception:
        pass

    # 内存
    try:
        from modules import system_info as si
        mem = si.get_memory_usage()
        if mem:
            info["内存"] = "总计 {}，可用 {}".format(
                mem.get("total", "—"), mem.get("available", "—"))
    except Exception:
        pass

    # 磁盘
    try:
        from modules import system_info as si
        disks = si.get_disk_usage()
        if disks:
            info["磁盘分区"] = "，".join(
                "{}（{}）".format(d["mount"], d["size"]) for d in disks)
    except Exception:
        pass

    # 网卡
    nics = _get_network_interfaces()
    if nics:
        info["网卡"] = "，".join(nics)

    return info


def _get_network_interfaces():
    """获取网卡列表。"""
    result = run_readonly(["ip", "-br", "addr"])
    nics = []
    for line in result.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 2:
            nics.append("{} {}".format(parts[0], parts[1]))
    return nics


# ---------------------------------------------------------------------------
# 3. 日志抓取
# ---------------------------------------------------------------------------

def collect_logs():
    """抓取关键日志片段，返回 dict {来源: 日志文本}。"""
    logs = {}

    # 系统日志（journalctl 最近 200 行）
    r = run_readonly(["journalctl", "-n", "200", "--no-pager"], timeout=30)
    logs["系统日志（journalctl）"] = r.output[:5000]

    # 内核日志
    r = run_readonly(["dmesg"], timeout=30)
    logs["内核日志（dmesg）"] = r.output[:5000]

    # 更新日志（apt history 尾部）
    r = run_readonly(["tail", "-n", "100", "/var/log/apt/history.log"], timeout=15)
    if r.ok:
        logs["更新日志（apt history）"] = r.output

    return logs


# ---------------------------------------------------------------------------
# 4. 导出诊断包
# ---------------------------------------------------------------------------

def export_diagnostic(dest_dir=None):
    """导出诊断包（系统信息 + 日志打包为 tar.gz）。

    参数：
        dest_dir: 导出目录，默认 ~/

    返回：
        tuple (ok, path, msg)
    """
    import tempfile
    import shutil

    dest_dir = dest_dir or os.path.expanduser("~")

    # 收集信息与日志
    sys_info = collect_system_info()
    logs = collect_logs()

    # 写入临时目录
    tmp = tempfile.mkdtemp(prefix="kylin-ops-diag-")

    try:
        # 系统信息
        with open(os.path.join(tmp, "system_info.txt"), "w", encoding="utf-8") as f:
            for k, v in sys_info.items():
                f.write("{}：{}\n".format(k, v))

        # 日志
        for name, content in logs.items():
            safe_name = name.replace("（", "(").replace("）", ")").replace(" ", "_")
            with open(os.path.join(tmp, safe_name + ".txt"), "w",
                      encoding="utf-8") as f:
                f.write(content)

        # 打包
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        tar_name = "kylin-ops-diagnostic_{}.tar.gz".format(timestamp)
        tar_path = os.path.join(dest_dir, tar_name)

        result = run(["tar", "-czf", tar_path, "-C", tmp, "."], timeout=60)
        if not result.ok:
            return False, "", "打包失败：{}".format(result.output)

        return True, tar_path, "诊断包已导出"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
