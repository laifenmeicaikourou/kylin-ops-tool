# -*- coding: utf-8 -*-
"""麒麟运维工具 - 提权与命令白名单。

采用「局部提权 + 命令白名单」方案：
- 程序以普通用户运行；
- 只有高风险动作才通过 sudo 临时提权；
- 提权命令必须在白名单内，白名单之外的命令禁止提权执行。

密码缓存机制（一次输入、本次运行免密）：
- 首次提权时弹出图形密码框，用户输入一次管理员密码；
- 密码验证通过后缓存在内存中（仅本次进程生命周期有效，退出即清除）；
- 本次运行内后续所有提权动作自动使用缓存密码，不再重复询问；
- 即使 sudo 时间戳过期，也会用缓存密码静默重新验证，不会再次弹框。

注意：本文件须兼容 Python 3.8。
"""

from app.utils.runner import run

# ---------------------------------------------------------------------------
# 命令白名单（高风险、需提权执行的命令）
# ---------------------------------------------------------------------------

# 允许提权执行的命令集合（由各模块在导入时通过 register_privileged_command 登记）
PRIVILEGED_COMMANDS = set()

# 缓存的管理员密码（仅内存，进程退出即清除，不落盘）
_cached_password = None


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


def _prompt_password():
    """弹出图形密码框，返回用户输入的密码；取消返回 None。"""
    try:
        from PySide6.QtWidgets import QInputDialog, QLineEdit
    except Exception:
        return None
    text, ok = QInputDialog.getText(
        None, "管理员授权", "请输入管理员密码：", QLineEdit.Password)
    return text if (ok and text) else None


def _warn_password_error():
    """密码错误提示。"""
    try:
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.warning(None, "授权失败", "密码错误，请重新输入。")
    except Exception:
        pass


def _get_valid_password():
    """获取有效密码：优先用缓存（静默验证），失效则重新弹框验证。

    返回：
        str 有效密码；None 表示用户取消。
    """
    global _cached_password

    # 已有缓存密码：静默验证是否仍有效（-k 强制走密码验证，不依赖时间戳）
    if _cached_password:
        probe = run(
            ["sudo", "-S", "-p", "", "-k", "true"],
            timeout=10, input_text=_cached_password + "\n")
        if probe.ok:
            return _cached_password
        _cached_password = None  # 密码已失效（如用户改密），清除缓存

    # 无缓存或缓存失效：弹框获取并验证，直到成功或用户取消
    while True:
        password = _prompt_password()
        if password is None:
            return None
        probe = run(
            ["sudo", "-S", "-p", "", "-k", "true"],
            timeout=10, input_text=password + "\n")
        if probe.ok:
            _cached_password = password
            return password
        _warn_password_error()


def run_privileged(command_list, timeout=120):
    """以管理员权限执行命令（仅在白名单内允许）。

    参数：
        command_list: list，命令及其参数
        timeout: 超时秒数

    返回：
        CommandResult

    安全约束：
        - 命令首词必须在 PRIVILEGED_COMMANDS 白名单内，否则拒绝执行；
        - 首次调用弹出密码框，验证通过后缓存，后续调用免密。
    """
    if not is_allowed_privileged(command_list):
        return run([]).__class__(-4, "", "命令不在提权白名单内，已拒绝执行：{}".format(
            command_list[0] if command_list else ""))

    password = _get_valid_password()
    if password is None:
        return run([]).__class__(-5, "", "用户取消授权")

    # 用缓存密码经 stdin 传给 sudo 执行；-k 强制走密码验证，行为确定
    full = ["sudo", "-S", "-p", "", "-k"] + command_list
    return run(full, timeout=timeout, input_text=password + "\n")


def register_privileged_command(command_name):
    """将一条命令登记进提权白名单。

    供各模块在初始化时注册其需要的提权命令，集中管理、便于审计。

    参数：
        command_name: str，命令名（如 "dpkg"、"apt-get"）
    """
    PRIVILEGED_COMMANDS.add(command_name)
