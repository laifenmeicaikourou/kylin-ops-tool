# -*- coding: utf-8 -*-
"""麒麟运维工具 - 命令执行统一封装。

所有系统命令都必须通过本模块执行，禁止在业务代码中直接调用 subprocess。
统一处理：超时、错误码、中文编码、返回值结构化。

注意：本文件须兼容 Python 3.8。
"""

import subprocess


class CommandResult(object):
    """命令执行结果的结构化封装。"""

    def __init__(self, returncode, stdout, stderr):
        self.returncode = returncode  # int，0 表示成功
        self.stdout = stdout          # str，标准输出（已解码）
        self.stderr = stderr          # str，标准错误（已解码）

    @property
    def ok(self):
        """是否执行成功。"""
        return self.returncode == 0

    @property
    def output(self):
        """合并后的输出（stdout + stderr）。

        麒麟部分命令把信息写到 stderr（如 kylin_activation_check），
        解析命令输出时建议优先用 output，避免漏读。
        """
        parts = []
        if self.stdout:
            parts.append(self.stdout)
        if self.stderr:
            parts.append(self.stderr)
        return "\n".join(parts).strip()

    def __repr__(self):
        return "CommandResult(returncode={}, stdout_len={}, stderr_len={})".format(
            self.returncode, len(self.stdout), len(self.stderr)
        )


def run(command, timeout=30, shell=False, input_text=None):
    """执行一条命令，返回 CommandResult。

    参数：
        command: list（推荐，如 ["df", "-h"]）或 str（须配合 shell=True）
        timeout: 超时秒数，超时抛出 subprocess.TimeoutExpired
        shell:   是否走 shell 解释（默认 False，更安全）
        input_text: 写入子进程 stdin 的文本（如给 sudo -S 传密码）

    返回：
        CommandResult

    说明：
        - 输出统一按 UTF-8 解码，遇非法字节用 errors="replace" 兜底，避免崩溃。
        - 调用方应检查 result.ok 判断成功与否，而非依赖异常。
    """
    try:
        proc = subprocess.run(
            command,
            shell=shell,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            input=input_text.encode("utf-8") if input_text is not None else None,
        )
        stdout = proc.stdout.decode("utf-8", errors="replace")
        stderr = proc.stderr.decode("utf-8", errors="replace")
        return CommandResult(proc.returncode, stdout, stderr)
    except subprocess.TimeoutExpired:
        return CommandResult(-1, "", "命令执行超时（{} 秒）".format(timeout))
    except FileNotFoundError:
        return CommandResult(-2, "", "命令不存在：{}".format(command))
    except Exception as exc:  # 兜底，避免未知异常中断界面
        return CommandResult(-3, "", "命令执行异常：{}".format(exc))


def run_readonly(command, timeout=30):
    """执行只读命令（语义别名，实际与 run 相同）。

    用于明确标注"该命令为只读查询、不修改系统"，便于代码审查与安全审计。
    """
    return run(command, timeout=timeout, shell=False)
