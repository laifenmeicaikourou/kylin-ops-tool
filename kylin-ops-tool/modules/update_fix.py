# -*- coding: utf-8 -*-
"""麒麟运维工具 - 更新修复模块（逻辑层）。

子功能：
1. 软件源检测（只读）
2. 更新重试（apt-get update + upgrade，提权）
3. 更新失败日志分析（只读）

注意：本文件须兼容 Python 3.8。
"""

from app.utils.runner import run_readonly
from app.utils.privilege import register_privileged_command, run_privileged

# 注册本模块需提权执行的命令
register_privileged_command("apt-get")


# ---------------------------------------------------------------------------
# 1. 软件源检测
# ---------------------------------------------------------------------------

def check_sources():
    """检测软件源配置（只读，复用 package_fix 的检测）。

    返回：
        dict，含 {sources: list[str], has_sources: bool}
    """
    try:
        from modules import package_fix as pf
        return pf.check_sources()
    except Exception:
        return {"sources": [], "has_sources": False}


# ---------------------------------------------------------------------------
# 2. 更新重试
# ---------------------------------------------------------------------------

def retry_update():
    """重新执行系统更新（提权）。

    顺序：apt-get update -> apt-get upgrade -y
    返回：
        list[(step_name, CommandResult)]
    """
    steps = []
    steps.append(("刷新软件源", run_privileged(["apt-get", "update"], timeout=600)))
    steps.append(("升级软件包", run_privileged(["apt-get", "upgrade", "-y"], timeout=1800)))
    return steps


# ---------------------------------------------------------------------------
# 3. 更新失败日志分析
# ---------------------------------------------------------------------------

def analyze_update_log():
    """分析更新日志，定位失败原因。

    返回：
        dict，含 {history_tail: str, errors: list[str]}
    """
    # 更新历史日志尾部
    history_tail = ""
    r = run_readonly(["tail", "-n", "50", "/var/log/apt/history.log"], timeout=15)
    if r.ok:
        history_tail = r.output

    # 终端日志中的错误
    errors = []
    r = run_readonly(["tail", "-n", "200", "/var/log/apt/term.log"], timeout=15)
    if r.ok:
        for line in r.output.splitlines():
            low = line.lower()
            if any(k in low for k in ("error", "failed", "失败", "错误", "e: ", "w: ")):
                errors.append(line.strip())

    return {"history_tail": history_tail, "errors": errors}
