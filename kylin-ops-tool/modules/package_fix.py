# -*- coding: utf-8 -*-
"""麒麟运维工具 - 软件包修复模块（逻辑层）。

子功能：
1. dpkg 依赖中断检测与修复（"ii"状态，dpkg --configure -a）
2. apt 修复三板斧（apt-get install -f / dpkg --configure -a / apt autoremove）
3. 软件源检测（sources.list、GPG 错误、源无法加锁）
4. 软件商店报错修复（商店报 0001-0005、dbus 异常）

设计原则：
- 「检测」为只读，普通用户可执行；
- 「修复」为高风险，须经提权白名单（pkexec）执行，且界面二次确认。

注意：本文件须兼容 Python 3.8。
"""

from app.utils.runner import run, run_readonly
from app.utils.privilege import register_privileged_command, run_privileged

# 注册本模块需要提权执行的命令
register_privileged_command("dpkg")
register_privileged_command("apt-get")
register_privileged_command("apt")

# 软件包相关锁文件
DPKG_LOCK_FILES = [
    "/var/lib/dpkg/lock",
    "/var/lib/dpkg/lock-frontend",
    "/var/cache/apt/archives/lock",
]


# ---------------------------------------------------------------------------
# 1. dpkg 依赖中断检测
# ---------------------------------------------------------------------------

def check_dpkg_broken():
    """检测 dpkg 是否存在依赖中断（"ii"状态）。

    返回：
        dict，含 {broken: bool, details: list[str]}
    """
    result = run_readonly(["dpkg", "--audit"])
    # dpkg --audit 有输出即表示存在中断包
    lines = [l for l in result.stdout.strip().splitlines() if l.strip()]
    broken = len(lines) > 0
    return {"broken": broken, "details": lines}


# ---------------------------------------------------------------------------
# 2. 软件包锁检测
# ---------------------------------------------------------------------------

def check_lock():
    """检测软件包管理相关锁是否被占用。

    返回：
        dict，含 {locked: bool, locks: list[str]}
    """
    import os

    locked = []
    for lock_path in DPKG_LOCK_FILES:
        if os.path.exists(lock_path) and os.path.getsize(lock_path) > 0:
            locked.append(lock_path)
    return {"locked": len(locked) > 0, "locks": locked}


# ---------------------------------------------------------------------------
# 3. 软件源检测
# ---------------------------------------------------------------------------

def check_sources():
    """检测软件源配置是否正常。

    返回：
        dict，含 {sources: list[str], has_sources: bool}
    """
    result = run_readonly(["sh", "-c",
                           "cat /etc/apt/sources.list 2>/dev/null; "
                           "cat /etc/apt/sources.list.d/*.list 2>/dev/null; "
                           "cat /etc/apt/sources.list.d/*.sources 2>/dev/null"])
    lines = []
    for line in result.stdout.splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            lines.append(line)
    return {"sources": lines, "has_sources": len(lines) > 0}


# ---------------------------------------------------------------------------
# 4. 修复动作（高风险，需提权 + 二次确认）
# ---------------------------------------------------------------------------

def fix_dpkg():
    """修复 dpkg 依赖中断：dpkg --configure -a（提权）。"""
    return run_privileged(["dpkg", "--configure", "-a"], timeout=300)


def fix_apt_three_axes():
    """apt 修复三板斧（提权）。

    顺序：apt-get install -f -> dpkg --configure -a -> apt autoremove
    返回每一步的结果列表。
    """
    steps = []
    steps.append(("第一斧：修复破损依赖", run_privileged(
        ["apt-get", "install", "-f", "-y"], timeout=600)))
    steps.append(("第二斧：修复 dpkg 状态", run_privileged(
        ["dpkg", "--configure", "-a"], timeout=300)))
    steps.append(("第三斧：清理无用包", run_privileged(
        ["apt", "autoremove", "-y"], timeout=600)))
    return steps


def fix_sources_gpg():
    """修复 GPG 错误：apt-get update 刷新源（提权，用于诊断源是否可用）。"""
    return run_privileged(["apt-get", "update"], timeout=600)
