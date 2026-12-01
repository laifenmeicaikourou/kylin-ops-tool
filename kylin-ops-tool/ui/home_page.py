# -*- coding: utf-8 -*-
"""麒麟运维工具 - 首页仪表盘页面。

首页内容：
- 一键体检大按钮
- 系统概况（4 个指标卡：系统版本 / 授权状态 / 磁盘占用 / 待处理项数）
- 常用工具快捷入口

注意：本文件须兼容 Python 3.8。
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QGridLayout,
    QScrollArea,
)

from app.theme import COLOR_TEXT_SUB, COLOR_PRIMARY


class _Card(QFrame):
    """统一样式的卡片容器。"""

    def __init__(self, parent=None):
        super(_Card, self).__init__(parent)
        self.setObjectName("card")


class _MetricCard(_Card):
    """单个指标卡：上方数值、下方标签。"""

    def __init__(self, label, value, parent=None):
        super(_MetricCard, self).__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(4)

        self.value_label = QLabel(value)
        self.value_label.setObjectName("metricValue")

        self.label_label = QLabel(label)
        self.label_label.setObjectName("metricLabel")

        layout.addWidget(self.value_label)
        layout.addWidget(self.label_label)

    def set_value(self, value):
        self.value_label.setText(value)


class HomePage(QWidget):
    """首页仪表盘。"""

    def __init__(self, parent=None):
        super(HomePage, self).__init__(parent)
        self._build_ui()

    def _build_ui(self):
        # 外层可滚动区域，避免窗口过小时内容被截断
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        container = QWidget()
        scroll.setWidget(container)

        outer = QVBoxLayout(container)
        outer.setContentsMargins(28, 24, 28, 24)
        outer.setSpacing(20)

        # 页面标题
        title = QLabel("首页")
        title.setObjectName("pageTitle")
        subtitle = QLabel("欢迎使用麒麟运维工具，快速了解并修复您的系统")
        subtitle.setObjectName("pageSubTitle")
        outer.addWidget(title)
        outer.addWidget(subtitle)

        # 一键体检大按钮
        self.scan_btn = QPushButton("一键体检")
        self.scan_btn.setObjectName("scanBtn")
        self.scan_btn.setCursor(Qt.PointingHandCursor)
        self.scan_btn.setMinimumHeight(70)
        outer.addWidget(self.scan_btn)

        scan_hint = QLabel("扫描系统健康，一键修复常见问题")
        scan_hint.setObjectName("pageSubTitle")
        scan_hint.setAlignment(Qt.AlignCenter)
        outer.addWidget(scan_hint)

        # 系统概况
        overview_title = QLabel("系统概况")
        overview_title.setObjectName("pageTitle")
        overview_title.setStyleSheet("font-size: 16px;")
        outer.addWidget(overview_title)

        grid = QGridLayout()
        grid.setSpacing(12)

        self.metric_version = _MetricCard("系统版本", "—")
        self.metric_license = _MetricCard("授权状态", "—")
        self.metric_disk = _MetricCard("磁盘占用", "—")
        self.metric_todo = _MetricCard("待处理项", "—")

        grid.addWidget(self.metric_version, 0, 0)
        grid.addWidget(self.metric_license, 0, 1)
        grid.addWidget(self.metric_disk, 1, 0)
        grid.addWidget(self.metric_todo, 1, 1)
        outer.addLayout(grid)

        # 常用工具
        tools_title = QLabel("常用工具")
        tools_title.setObjectName("pageTitle")
        tools_title.setStyleSheet("font-size: 16px;")
        outer.addWidget(tools_title)

        tools_row = QHBoxLayout()
        tools_row.setSpacing(12)
        for name in ("网络修复", "垃圾清理", "授权信息", "系统体检"):
            btn = QPushButton(name)
            btn.setObjectName("commonBtn")
            btn.setCursor(Qt.PointingHandCursor)
            tools_row.addWidget(btn)
        outer.addLayout(tools_row)

        outer.addStretch(1)

        # 整页布局：外层套 scroll
        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)
