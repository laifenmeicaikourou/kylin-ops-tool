# -*- coding: utf-8 -*-
"""麒麟运维工具 - 移入回收站。

清理类操作优先「移入回收站」而非物理删除，给用户反悔机会。
依赖系统 gio trash 命令。

注意：本文件须兼容 Python 3.8。
"""

from app.utils.runner import run


def trash(path):
    """将文件/目录移入系统回收站。

    参数：
        path: str，待移入回收站的文件或目录路径

    返回：
        tuple (ok: bool, msg: str)
    """
    result = run(["gio", "trash", path], timeout=30)
    if result.ok:
        return True, "已移入回收站：{}".format(path)
    return False, "移入回收站失败：{}".format(result.stderr.strip() or result.stdout.strip())


def trash_many(paths):
    """批量移入回收站。

    参数：
        paths: list[str]

    返回：
        tuple (ok: bool, failed: list[str], msg: str)
    """
    failed = []
    for p in paths:
        ok, _ = trash(p)
        if not ok:
            failed.append(p)
    if failed:
        return False, failed, "{} 项移入回收站失败".format(len(failed))
    return True, [], "共 {} 项已移入回收站".format(len(paths))
