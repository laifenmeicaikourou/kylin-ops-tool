# -*- coding: utf-8 -*-
"""麒麟运维工具 - 垃圾清理模块（逻辑层）。

清理项覆盖：应用缓存（搜狗/WPS）、浏览器缓存、系统/软件包缓存、
日志文件、回收站、缩略图缓存、即时通讯缓存、卸载残留。

设计原则：
1. 缓存路径因机器而异，采用「候选路径清单 + 动态探测」，只展示实际存在的项。
2. 扫描为只读（统计大小）；清理走 gio trash 移入回收站（不物理删除）。
3. 用户级缓存普通用户可清理；系统级缓存（apt/journal）需提权。

注意：本文件须兼容 Python 3.8。
"""

import os

from app.utils.runner import run, run_readonly
from app.utils.privilege import register_privileged_command, run_privileged
from app.utils.trash import trash

# 注册本模块需提权执行的命令
register_privileged_command("apt-get")
register_privileged_command("journalctl")


# ---------------------------------------------------------------------------
# 清理项候选清单
#
# 每项字段：
#   id      唯一标识
#   name    显示名
#   category 类别
#   paths   候选路径列表（扫描时取实际存在且大小>0 的）
#   method  清理方式：trash（移回收站）/ empty_trash（清空回收站）/
#           apt_clean（提权清理 apt）/ journal_vacuum（提权清理 journal）
# ---------------------------------------------------------------------------

CLEANUP_ITEMS = [
    {
        "id": "sogou_cache",
        "name": "搜狗输入法缓存",
        "category": "应用缓存",
        "paths": [
            "~/.config/sogoupinyin",
            "~/.config/SogouPY",
            "~/.config/sogou-qimpanel",
            "~/.cache/sogou",
        ],
        "method": "trash",
    },
    {
        "id": "wps_cache",
        "name": "WPS 办公缓存",
        "category": "应用缓存",
        "paths": [
            "~/.config/kingsoft",
            "~/.config/Kingsoft",
            "~/.cache/wps",
        ],
        "method": "trash",
    },
    {
        "id": "browser_cache",
        "name": "浏览器缓存",
        "category": "浏览器缓存",
        "paths": [
            "~/.cache/google-chrome",
            "~/.cache/chromium",
            "~/.cache/mozilla",
        ],
        "method": "trash",
    },
    {
        "id": "thumb_cache",
        "name": "缩略图缓存",
        "category": "系统缓存",
        "paths": [
            "~/.cache/thumbnails",
        ],
        "method": "trash",
    },
    {
        "id": "im_cache",
        "name": "即时通讯缓存",
        "category": "即时通讯",
        "paths": [
            "~/.config/wechat",
            "~/.config/WeChat",
            "~/.config/weixin",
            "~/.cache/wechat",
            "~/.cache/weixin",
            "~/.local/share/qwechat",
            "~/.config/dingtalk",
        ],
        "method": "trash",
    },
    {
        "id": "trash_bin",
        "name": "回收站",
        "category": "回收站",
        "paths": [
            "~/.local/share/Trash",
        ],
        "method": "empty_trash",
    },
    {
        "id": "apt_cache",
        "name": "软件包缓存（apt）",
        "category": "系统缓存",
        "paths": [
            "/var/cache/apt/archives",
        ],
        "method": "apt_clean",
    },
    {
        "id": "journal_log",
        "name": "系统日志（journal）",
        "category": "日志文件",
        "paths": [
            "/var/log/journal",
        ],
        "method": "journal_vacuum",
    },
]


# ---------------------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------------------

def _expand(path):
    """展开 ~ 为用户家目录。"""
    return os.path.expanduser(path)


def _dir_size(path):
    """获取目录占用大小（人类可读字符串），失败返回 "0"。

    用 du -s -h 统计，避免自己递归遍历的低效与权限问题。
    注意：du 遇到个别无权限子目录时会返回非 0 退出码，但 stdout 仍有
    有效输出，故此处不依赖 returncode，只判断 stdout 是否有内容。
    """
    result = run_readonly(["du", "-s", "-h", path], timeout=60)
    if result.stdout.strip():
        return result.stdout.strip().split()[0]
    return "0"


def _human_to_bytes(s):
    """粗略把 du -h 输出（如 724M、4.9G）转成字节数，用于排序。"""
    s = s.strip().upper()
    try:
        if s.endswith("K"):
            return float(s[:-1]) * 1024
        if s.endswith("M"):
            return float(s[:-1]) * 1024 * 1024
        if s.endswith("G"):
            return float(s[:-1]) * 1024 * 1024 * 1024
        if s.endswith("T"):
            return float(s[:-1]) * 1024 * 1024 * 1024 * 1024
        return float(s)
    except ValueError:
        return 0.0


# ---------------------------------------------------------------------------
# 扫描
# ---------------------------------------------------------------------------

def scan_junk():
    """扫描所有清理项，返回实际存在的清理项及其大小。

    返回：
        list[dict]，每项含 {id, name, category, size, size_bytes, paths, method}
        按大小降序排列；不存在的项不返回。
    """
    results = []
    for item in CLEANUP_ITEMS:
        existing_paths = []
        total_bytes = 0.0

        for p in item["paths"]:
            expanded = _expand(p)
            if os.path.exists(expanded):
                size_str = _dir_size(expanded)
                size_bytes = _human_to_bytes(size_str)
                # 大小 > 0 才计入
                if size_bytes > 0:
                    existing_paths.append(expanded)
                    total_bytes += size_bytes

        if existing_paths:
            results.append({
                "id": item["id"],
                "name": item["name"],
                "category": item["category"],
                "size": _bytes_to_human(total_bytes),
                "size_bytes": total_bytes,
                "paths": existing_paths,
                "method": item["method"],
            })

    # 按大小降序
    results.sort(key=lambda x: x["size_bytes"], reverse=True)
    return results


def _bytes_to_human(n):
    """字节数转人类可读字符串。"""
    if n >= 1024 * 1024 * 1024:
        return "{:.1f}G".format(n / (1024 * 1024 * 1024))
    if n >= 1024 * 1024:
        return "{:.1f}M".format(n / (1024 * 1024))
    if n >= 1024:
        return "{:.1f}K".format(n / 1024)
    return "{}B".format(int(n))


def get_total_size():
    """获取所有可清理项的总大小（人类可读）。"""
    items = scan_junk()
    total = sum(it["size_bytes"] for it in items)
    return _bytes_to_human(total)


# ---------------------------------------------------------------------------
# 清理动作
# ---------------------------------------------------------------------------

def clean_item(item_id):
    """清理单个清理项。

    参数：
        item_id: str，清理项 id

    返回：
        tuple (ok: bool, msg: str)
    """
    # 找到对应项
    item = None
    for it in CLEANUP_ITEMS:
        if it["id"] == item_id:
            item = it
            break
    if item is None:
        return False, "未找到清理项：{}".format(item_id)

    method = item["method"]

    # 方式一：移入回收站
    if method == "trash":
        ok_all = True
        msgs = []
        for p in item["paths"]:
            expanded = _expand(p)
            if os.path.exists(expanded):
                ok, msg = trash(expanded)
                msgs.append(msg)
                if not ok:
                    ok_all = False
        return ok_all, "；".join(msgs) if msgs else "无内容可清理"

    # 方式二：清空回收站
    if method == "empty_trash":
        result = run(["gio", "trash", "--empty"], timeout=120)
        if result.ok:
            return True, "回收站已清空"
        return False, "清空回收站失败：{}".format(result.output)

    # 方式三：apt 缓存清理（提权）
    if method == "apt_clean":
        result = run_privileged(["apt-get", "clean"], timeout=300)
        if result.ok:
            return True, "软件包缓存已清理"
        return False, "清理软件包缓存失败：{}".format(result.output)

    # 方式四：journal 日志清理（提权，保留最近 7 天）
    if method == "journal_vacuum":
        result = run_privileged(
            ["journalctl", "--vacuum-time=7d"], timeout=300)
        if result.ok:
            return True, "系统日志已清理（保留最近 7 天）"
        return False, "清理系统日志失败：{}".format(result.output)

    return False, "未知清理方式：{}".format(method)


def clean_items(item_ids):
    """批量清理多个清理项。

    返回：
        tuple (ok_count: int, fail_count: int, detail: list[str])
    """
    detail = []
    ok_count = 0
    fail_count = 0
    for item_id in item_ids:
        ok, msg = clean_item(item_id)
        if ok:
            ok_count += 1
        else:
            fail_count += 1
        detail.append("{}：{}".format(
            "✓" if ok else "✗", msg))
    return ok_count, fail_count, detail
