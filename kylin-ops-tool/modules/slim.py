# -*- coding: utf-8 -*-
"""麒麟运维工具 - 系统瘦身模块（逻辑层）。

子功能：
1. 大文件扫描（家目录 >100MB 文件，只读）
2. 选择性清理（用户勾选后移入回收站）

注意：本文件须兼容 Python 3.8。
"""

import os

from app.utils.runner import run_readonly
from app.utils.trash import trash

# 默认扫描阈值与数量上限
DEFAULT_MIN_SIZE_MB = 100
DEFAULT_LIMIT = 50


def _bytes_to_human(n):
    """字节数转人类可读字符串。"""
    if n >= 1024 * 1024 * 1024:
        return "{:.2f}G".format(n / (1024 * 1024 * 1024))
    if n >= 1024 * 1024:
        return "{:.1f}M".format(n / (1024 * 1024))
    if n >= 1024:
        return "{:.1f}K".format(n / 1024)
    return "{}B".format(int(n))


def scan_large_files(min_size_mb=DEFAULT_MIN_SIZE_MB, limit=DEFAULT_LIMIT):
    """扫描家目录中大于指定大小的大文件。

    参数：
        min_size_mb: 最小文件大小（MB）
        limit: 最多返回条数

    返回：
        list[dict]，每项含 {path, size_bytes, size, name}，按大小降序。
    """
    home = os.path.expanduser("~")
    result = run_readonly(
        ["find", home, "-type", "f",
         "-size", "+{}M".format(min_size_mb),
         "-printf", "%s\t%p\n"],
        timeout=120)

    files = []
    for line in result.stdout.splitlines():
        parts = line.split("\t", 1)
        if len(parts) != 2:
            continue
        try:
            size_bytes = int(parts[0])
        except ValueError:
            continue
        path = parts[1]
        files.append({
            "path": path,
            "name": os.path.basename(path),
            "size_bytes": size_bytes,
            "size": _bytes_to_human(size_bytes),
        })

    files.sort(key=lambda x: x["size_bytes"], reverse=True)
    return files[:limit]


def clean_files(paths):
    """将勾选的大文件移入回收站（可还原，不物理删除）。

    返回：
        tuple (ok_count, fail_count, detail: list[str])
    """
    ok_count = 0
    fail_count = 0
    detail = []
    for p in paths:
        ok, msg = trash(p)
        if ok:
            ok_count += 1
        else:
            fail_count += 1
        detail.append("{} {}".format("✓" if ok else "✗", msg))
    return ok_count, fail_count, detail
