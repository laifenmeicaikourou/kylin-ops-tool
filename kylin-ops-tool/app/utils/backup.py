# -*- coding: utf-8 -*-
"""麒麟运维工具 - 文件备份。

贯彻「文件安全红线」：修改/删除用户文件前，必须先备份，确认可还原才动手。
所有备份统一存放到 ~/.kylin-ops-tool/backup/。

注意：本文件须兼容 Python 3.8。
"""

import os
import shutil
import time

# 备份根目录
BACKUP_DIR = os.path.expanduser("~/.kylin-ops-tool/backup")


def ensure_backup_dir():
    """确保备份目录存在，返回其绝对路径。"""
    if not os.path.isdir(BACKUP_DIR):
        os.makedirs(BACKUP_DIR, exist_ok=True)
    return BACKUP_DIR


def backup_file(path):
    """备份单个文件。

    将 <path> 复制到备份目录，文件名追加时间戳，避免覆盖历史备份。

    参数：
        path: str，待备份文件的绝对路径

    返回：
        tuple (ok: bool, backup_path: str, msg: str)
        - 成功：ok=True，backup_path 为备份后文件路径
        - 失败：ok=False，msg 说明原因
    """
    if not os.path.exists(path):
        return False, "", "文件不存在，无法备份：{}".format(path)

    ensure_backup_dir()
    base = os.path.basename(path)
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    backup_path = os.path.join(BACKUP_DIR, "{}.bak-{}".format(base, timestamp))

    try:
        shutil.copy2(path, backup_path)
        return True, backup_path, "已备份到 {}".format(backup_path)
    except Exception as exc:
        return False, "", "备份失败：{}".format(exc)


def backup_files(paths):
    """批量备份多个文件。

    参数：
        paths: list[str]，待备份文件路径列表

    返回：
        tuple (ok: bool, backup_paths: list[str], msg: str)
        任一文件备份失败即整体返回失败（先备份全部成功才算通过，避免半途修改）。
    """
    backup_paths = []
    for p in paths:
        ok, bpath, msg = backup_file(p)
        if not ok:
            return False, backup_paths, "备份中止于 {}：{}".format(p, msg)
        backup_paths.append(bpath)
    return True, backup_paths, "共备份 {} 个文件".format(len(paths))


def get_backup_dir():
    """返回备份目录路径（供界面展示）。"""
    return BACKUP_DIR
