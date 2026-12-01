# -*- coding: utf-8 -*-
"""麒麟运维工具 - 首页仪表盘页面。

首页内容：
- 一键体检大按钮（跳转系统体检）
- 系统概况（4 个指标卡：系统版本 / 授权状态 / 磁盘占用 / 待处理项）
- 常用工具快捷入口（带模块色块，点击跳转对应模块）

注意：本文件须兼容 Python 3.8。
"""

from PySide6.QtCore import Qt, Signal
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

from app.theme import (
    COLOR_BLUE,
    COLOR_GREEN,
    COLOR_ORANGE,
    COLOR_PRIMARY,
    COLOR_TEXT_SUB,
    COLOR_BORDER,
    COLOR_CARD_BG,
)


# 常用工具定义：(模块 key, 名称, 描述, 色块颜色)
TOOLS = [
    ("system_check", "系统体检", "电脑状态怎么样？", COLOR_BLUE),
    ("package_fix", "软件包修复", "装软件装不上？", COLOR_GREEN),
    ("license_info", "授权信息", "系统激活了吗？", COLOR_ORANGE),
    ("network_fix", "网络修复", "上不了网？", COLOR_BLUE),
]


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
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(4)

        self.value_label = QLabel(value)
        self.value_label.setObjectName("metricValue")

        self.label_label = QLabel(label)
        self.label_label.setObjectName("metricLabel")

        layout.addWidget(self.value_label)
        layout.addWidget(self.label_label)

    def set_value(self, value):
        self.value_label.setText(value)


class _ToolCard(QFrame):
    """常用工具入口卡片：色块 + 名称 + 描述，点击跳转。"""

    clicked = Signal(str)

    def __init__(self, key, name, desc, color, parent=None):
        super(_ToolCard, self).__init__(parent)
        self._key = key
        self._normal_border = COLOR_BORDER
        self._hover_border = COLOR_PRIMARY

        self.setObjectName("card")
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet(
            "#card { border: 1px solid %s; border-radius: 10px; "
            "background-color: %s; }" % (self._normal_border, COLOR_CARD_BG))

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(6)

        # 顶部：色块圆点 + 名称
        top = QHBoxLayout()
        top.setSpacing(8)

        dot = QLabel()
        dot.setFixedSize(10, 10)
        dot.setStyleSheet(
            "background-color: %s; border-radius: 5px;" % color)

        name_label = QLabel(name)
        name_label.setObjectName("sectionTitle")

        top.addWidget(dot)
        top.addWidget(name_label)
        top.addStretch(1)
        layout.addLayout(top)

        # 描述
        desc_label = QLabel(desc)
        desc_label.setObjectName("pageSubTitle")
        layout.addWidget(desc_label)

        layout.addStretch(1)

    def enterEvent(self, event):
        self.setStyleSheet(
            "#card { border: 1px solid %s; border-radius: 10px; "
            "background-color: %s; }" % (self._hover_border, COLOR_CARD_BG))
        super(_ToolCard, self).enterEvent(event)

    def leaveEvent(self, event):
        self.setStyleSheet(
            "#card { border: 1px solid %s; border-radius: 10px; "
            "background-color: %s; }" % (self._normal_border, COLOR_CARD_BG))
        super(_ToolCard, self).leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self._key)
        super(_ToolCard, self).mousePressEvent(event)


class HomePage(QWidget):
    """首页仪表盘。

    参数：
        navigate: 回调函数，接收模块 key，用于切换页面。
    """

    def __init__(self, navigate=None, parent=None):
        super(HomePage, self).__init__(parent)
        self._navigate = navigate
        self._build_ui()
        self._load_metrics()

    # ------------------------------------------------------------------
    # UI 构建
    # ------------------------------------------------------------------

    def _build_ui(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        container = QWidget()
        scroll.setWidget(container)

        outer = QVBoxLayout(container)
        outer.setContentsMargins(32, 28, 32, 28)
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
        self.scan_btn.setMinimumHeight(76)
        self.scan_btn.clicked.connect(self._on_scan)
        outer.addWidget(self.scan_btn)

        scan_hint = QLabel("扫描系统健康，一键修复常见问题")
        scan_hint.setObjectName("pageSubTitle")
        scan_hint.setAlignment(Qt.AlignCenter)
        outer.addWidget(scan_hint)

        # 系统概况
        overview_title = QLabel("系统概况")
        overview_title.setObjectName("sectionTitle")
        outer.addWidget(overview_title)

        grid = QGridLayout()
        grid.setSpacing(14)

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
        tools_title.setObjectName("sectionTitle")
        outer.addWidget(tools_title)

        tools_grid = QGridLayout()
        tools_grid.setSpacing(14)
        for i, (key, name, desc, color) in enumerate(TOOLS):
            card = _ToolCard(key, name, desc, color)
            card.clicked.connect(self._navigate_to)
            tools_grid.addWidget(card, i // 2, i % 2)
        outer.addLayout(tools_grid)

        outer.addStretch(1)

        # 整页布局：外层套 scroll
        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)

    # ------------------------------------------------------------------
    # 交互
    # ------------------------------------------------------------------

    def _on_scan(self):
        """一键体检：跳转到系统体检页面。"""
        self._navigate_to("system_check")

    def _navigate_to(self, key):
        """触发页面切换。"""
        if self._navigate is not None:
            self._navigate(key)

    # ------------------------------------------------------------------
    # 指标卡数据
    # ------------------------------------------------------------------

    def _load_metrics(self):
        """加载系统概况指标卡的真实数据（轻量查询，避免卡顿）。"""
        # 系统版本
        try:
            from modules import license_info as li
            info = li.get_serial_info()
            if "error" not in info:
                version = "{} {}".format(
                    info.get("milestone", ""), info.get("arch", "")).strip()
                self.metric_version.set_value(version or "—")
        except Exception:
            pass

        # 授权状态
        try:
            from modules import license_info as li
            status = li.get_activation_status()
            self.metric_license.set_value(
                "已激活" if status.get("activated") else "未激活")
        except Exception:
            pass

        # 磁盘占用（根分区）
        try:
            from modules import system_check as sc
            disks = sc.get_disk_usage()
            root = next((d for d in disks if d["mount"] == "/"), None)
            if root:
                self.metric_disk.set_value(root["percent"])
        except Exception:
            pass

        # 待处理项（暂用占位，待一键体检汇总功能实现后回填）
        self.metric_todo.set_value("—")
