# -*- coding: utf-8 -*-
"""麒麟运维工具 - 模块占位页面。

8 大模块在功能未实现前，先展示统一的占位页，保证导航可切换。
后续每个模块会替换为独立的真实页面文件。

注意：本文件须兼容 Python 3.8。
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel


class PlaceholderPage(QWidget):
    """通用模块占位页。"""

    def __init__(self, title, subtitle, parent=None):
        super(PlaceholderPage, self).__init__(parent)
        self._build_ui(title, subtitle)

    def _build_ui(self, title, subtitle):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(8)

        title_label = QLabel(title)
        title_label.setObjectName("pageTitle")
        layout.addWidget(title_label)

        sub_label = QLabel(subtitle)
        sub_label.setObjectName("pageSubTitle")
        layout.addWidget(sub_label)

        layout.addStretch(1)

        hint = QLabel("该模块功能开发中……")
        hint.setObjectName("placeholder")
        hint.setAlignment(Qt.AlignCenter)
        layout.addWidget(hint)

        layout.addStretch(1)


# 8 大模块的占位页定义：(标题, 副标题)
MODULE_PLACEHOLDERS = [
    ("system_check", "系统体检", "电脑状态怎么样？"),
    ("package_fix", "软件包修复", "装软件装不上？"),
    ("license_info", "授权信息", "系统激活了吗？"),
    ("junk_clean", "垃圾清理", "电脑变卡变满？"),
    ("slim", "系统瘦身", "电脑空间不够？"),
    ("log_inspect", "日志与巡检", "帮我看下系统状态"),
    ("network_fix", "网络修复", "上不了网？"),
    ("update_fix", "更新修复", "系统更新失败了？"),
]


def create_module_pages():
    """创建并返回 8 个模块占位页，dict: key -> QWidget。"""
    pages = {}
    for key, title, subtitle in MODULE_PLACEHOLDERS:
        pages[key] = PlaceholderPage(title, subtitle)
    return pages
