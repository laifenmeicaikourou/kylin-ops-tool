# -*- coding: utf-8 -*-
"""麒麟运维工具 - 系统体检模块（逻辑层）。

子功能：
1. 磁盘占用分析（只读）
2. 内存/进程占用（只读）
3. 硬件信息（只读）
4. 开机启动项管理（查看为只读，禁用为确认后提权）

本文件只负责「取数据 + 返回结构化结果」，不涉及任何界面。
命令输出可能因麒麟本地化而为中文，解析时做兼容处理。

注意：本文件须兼容 Python 3.8。
"""

from app.utils.runner import run_readonly

# 启动项可能存在的目录
AUTOSTART_DIRS = [
    "~/.config/autostart",
    "/etc/xdg/autostart",
]


# ---------------------------------------------------------------------------
# 1. 磁盘占用分析
# ---------------------------------------------------------------------------

def get_disk_usage():
    """获取各分区磁盘占用（仅真实物理磁盘分区，排除 tmpfs/udev 等虚拟文件系统）。

    返回：
        list[dict]，每项含 {filesystem, size, used, avail, percent, mount}
    """
    result = run_readonly(["df", "-h"])
    if not result.ok:
        return []

    # 虚拟文件系统类型，不作为「磁盘占用」展示
    VIRTUAL_FS = {"tmpfs", "devtmpfs", "udev", "overlay", "squashfs",
                  "cgroup", "cgroup2", "shm", "proc", "sysfs", "devpts"}

    lines = result.stdout.strip().splitlines()
    disks = []
    for line in lines[1:]:  # 跳过表头
        parts = line.split()
        # df -h 输出：文件系统 容量 已用 可用 已用% 挂载点
        if len(parts) < 6:
            continue
        filesystem = parts[0]
        mount = parts[-1]
        # 排除虚拟文件系统（按类型名或挂载点特征）
        fs_name = filesystem.split("/")[-1]
        if fs_name in VIRTUAL_FS or filesystem in VIRTUAL_FS:
            continue
        if mount.startswith("/dev") or mount.startswith("/sys") or mount.startswith("/proc") or mount.startswith("/run"):
            continue
        disks.append({
            "filesystem": filesystem,
            "size": parts[1],
            "used": parts[2],
            "avail": parts[3],
            "percent": parts[4],
            "mount": mount,
        })
    return disks


# ---------------------------------------------------------------------------
# 2. 内存/进程占用
# ---------------------------------------------------------------------------

def get_memory_usage():
    """获取内存占用概况。

    返回：
        dict，含 {total, used, free, available}（单位已含在字符串中）
    """
    result = run_readonly(["free", "-h"])
    if not result.ok:
        return {}

    # free -h 输出两行：Mem: ...   Swap: ...
    lines = result.stdout.strip().splitlines()
    mem_line = None
    for line in lines:
        if line.startswith("内存") or line.lower().startswith("mem"):
            mem_line = line
            break

    if not mem_line:
        return {}

    parts = mem_line.split()
    # 麒麟中文："内存：" 已用 空闲 共享 缓冲/缓存 可用
    # 通用英文："Mem:"  total  used  free  shared  buff/cache  available
    # 统一按「去掉首列标签后的剩余列」解析
    values = parts[1:]
    keys = ["total", "used", "free", "shared", "buff_cache", "available"]
    result_dict = {}
    for i, k in enumerate(keys):
        if i < len(values):
            result_dict[k] = values[i]
    return result_dict


def get_top_processes(limit=10):
    """获取占用内存最高的前 N 个进程。

    返回：
        list[dict]，每项含 {pid, user, mem, command}
    """
    result = run_readonly(["ps", "aux", "--sort=-%mem"])
    if not result.ok:
        return []

    lines = result.stdout.strip().splitlines()
    procs = []
    for line in lines[1:limit + 1]:
        parts = line.split(None, 10)  # 最多切 11 段，命令可能含空格
        if len(parts) < 11:
            continue
        procs.append({
            "user": parts[0],
            "pid": parts[1],
            "mem": parts[3],
            "command": parts[10],
        })
    return procs


# ---------------------------------------------------------------------------
# 3. 硬件信息
# ---------------------------------------------------------------------------

def get_cpu_info():
    """获取 CPU 信息（型号、核心数）。"""
    result = run_readonly(["lscpu"])
    if not result.ok:
        return {}

    info = {}
    for line in result.stdout.splitlines():
        line = line.strip()
        # 兼容中英文 lscpu 输出：冒号分隔
        if "：" in line:
            key, _, value = line.partition("：")
        elif ":" in line:
            key, _, value = line.partition(":")
        else:
            continue
        key = key.strip()
        value = value.strip()
        if "型号名称" in key or "Model name" in key:
            info["model"] = value
        elif "CPU" == key or "CPU(s)" == key:
            info["cores"] = value
        elif "架构" in key or "Architecture" in key:
            info["arch"] = value
    return info


def get_disk_info():
    """获取硬盘信息（设备、大小）。"""
    result = run_readonly(["lsblk", "-d", "-o", "NAME,SIZE,TYPE"])
    if not result.ok:
        return []

    disks = []
    for line in result.stdout.strip().splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 2 and parts[-1] == "disk":
            disks.append({"name": parts[0], "size": parts[1]})
    return disks


def get_memory_hardware():
    """获取物理内存条信息（需 root，可能失败）。"""
    result = run_readonly(["dmidecode", "-t", "memory"])
    if not result.ok:
        return {"error": "读取内存硬件信息需要管理员权限"}

    # 简单提取总条数与总容量
    total_size = 0
    count = 0
    for line in result.stdout.splitlines():
        line = line.strip()
        if "Size:" in line and "No Module" not in line:
            # 形如 "Size: 8 GB" 或 "Size: 8192 MB"
            size_str = line.split(":", 1)[-1].strip()
            import re
            m = re.search(r"(\d+)\s*(GB|MB)", size_str)
            if m:
                val = int(m.group(1))
                unit = m.group(2)
                if unit == "GB":
                    total_size += val
                elif unit == "MB":
                    total_size += val // 1024
                count += 1
    return {"count": count, "total_gb": total_size}


def get_hardware_info():
    """汇总硬件信息。

    返回：
        dict，含 cpu、disks、memory 三类信息。
    """
    return {
        "cpu": get_cpu_info(),
        "disks": get_disk_info(),
        "memory": get_memory_hardware(),
    }


# ---------------------------------------------------------------------------
# 4. 开机启动项管理（查看为只读）
# ---------------------------------------------------------------------------

def get_startup_items():
    """读取开机启动项列表。

    返回：
        list[dict]，每项含 {name, path, source}
        source 标记来源：user（用户级）/ system（系统级）
    """
    import os

    items = []
    for dir_pattern in AUTOSTART_DIRS:
        d = os.path.expanduser(dir_pattern)
        source = "user" if dir_pattern.startswith("~") else "system"
        if not os.path.isdir(d):
            continue
        try:
            for fname in sorted(os.listdir(d)):
                if fname.endswith(".desktop"):
                    items.append({
                        "name": fname.replace(".desktop", ""),
                        "path": os.path.join(d, fname),
                        "source": source,
                    })
        except OSError:
            continue
    return items
