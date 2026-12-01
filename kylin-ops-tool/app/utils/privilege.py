# -*- coding: utf-8 -*-
"""麒麟运维工具 - 提权与命令白名单。

采用「局部提权 + 命令白名单」方案：
- 程序以普通用户运行；
- 只有高风险动作才通过 pkexec 临时提权；
- 提权命令必须在白名单内，白名单之外的命令禁止提权执行。

注意：本文件须兼容 Python 3.8。
"""

import shlex

from app.utils.runner import run

# ---------------------------------------------------------------------------
# 命令白名单（高风险、需提权执行的命令）
#
# 格式：命令关键字 -> 允许与否
# 白名单设计原则：
#   1. 只放「必要且安全」的写操作命令；
#   2. 能用只读方式完成的，绝不进白名单；
#   3. 每个模块新增提权命令时，必须在此登记并说明用途。
#
# 当前阶段（骨架期）白名单为空，随模块开发逐步补充。
# ---------------------------------------------------------------------------

# 允许提权执行的命令前缀集合（例如 "dpkg"、"apt-get" 等）
PRIVILEGED_COMMANDS = set()


def is_allowed_privileged(command_list):
    """判断一条命令是否在提权白名单内。

    参数：
        command_list: list，命令及其参数（如 ["dpkg", "--configure", "-a"]）

    返回：
        bool，命令首词是否在白名单内。
    """
    if not command_list:
        return False
    head = command_list[0]
    # 取命令的 basename（去掉路径）
    head_name = head.split("/")[-1]
    return head_name in PRIVILEGED_COMMANDS


def run_privileged(command_list, timeout=120):
    """以 pkexec 提权执行命令（仅在白名单内允许）。

    参数：
        command_list: list，命令及其参数
        timeout: 超时秒数

    返回：
        CommandResult

    安全约束：
        - 命令首词必须在 PRIVILEGED_COMMANDS 白名单内，否则拒绝执行并返回失败；
        - 实际执行时通过 pkexec 弹出授权框，由用户输入密码。
    """
    if not is_allowed_privileged(command_list):
        return run([]).__class__(-4, "", "命令不在提权白名单内，已拒绝执行：{}".format(
            command_list[0] if command_list else ""))

    # 构造 pkexec 命令：pkexec <原命令...>
    full = ["pkexec"] + command_list
    return run(full, timeout=timeout, shell=False)


def register_privileged_command(command_name):
    """将一条命令登记进提权白名单。

    供各模块在初始化时注册其需要的提权命令，集中管理、便于审计。

    参数：
        command_name: str，命令名（如 "dpkg"、"apt-get"）
    """
    PRIVILEGED_COMMANDS.add(command_name)
