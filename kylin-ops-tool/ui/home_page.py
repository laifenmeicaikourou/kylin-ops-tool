# -*- coding: utf-8 -*-
"""麒麟运维工具 - 首页（系统信息看板）。

首页默认加载后直接展示：
1. 系统概况（系统版本、架构）
2. 磁盘占用（各分区占用表格）
3. 硬件信息（CPU、硬盘、内存）
4. 进程信息（内存占用前 10）

布局采用「卡片 + 键值对齐 + 表格」，层次清晰、阅读舒适。

注意：本文件须兼容 Python 3.8。
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QFrame,
    QGridLayout,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
)


def _section_card(title_text):
    """创建一个「标题 + 内容容器」的卡片，返回 (card, content_layout)。"""
    card = QFrame()
    card.setObjectName("card")
    layout = QVBoxLayout(card)
    layout.setContentsMargins(20, 16, 20, 16)
    layout.setSpacing(12)

    title = QLabel(title_text)
    title.setObjectName("sectionTitle")
    layout.addWidget(title)

    content = QVBoxLayout()
    content.setSpacing(8)
    layout.addLayout(content)

    return card, content


def _kv_grid(rows):
    """将 [(label, value), ...] 渲染为两列对齐的键值网格。

    返回一个 QGridLayout，label 列右对齐、value 列左对齐。
    """
    grid = QGridLayout()
    grid.setHorizontalSpacing(24)
    grid.setVerticalSpacing(10)
    grid.setColumnStretch(0, 0)
    grid.setColumnStretch(1, 1)

    for i, (label_text, value_text) in enumerate(rows):
        label = QLabel(label_text)
        label.setObjectName("metricLabel")
        label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        value = QLabel(value_text)
        value.setObjectName("kvValue")
        value.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        value.setTextInteractionFlags(Qt.TextSelectableByMouse)

        grid.addWidget(label, i, 0)
        grid.addWidget(value, i, 1)

    return grid


def _make_table(headers):
    """创建统一风格表格。"""
    table = QTableWidget()
    table.setColumnCount(len(headers))
    table.setHorizontalHeaderLabels(headers)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    table.verticalHeader().setVisible(False)
    table.setEditTriggers(QTableWidget.NoEditTriggers)
    table.setSelectionBehavior(QTableWidget.SelectRows)
    table.setAlternatingRowColors(True)
    table.setShowGrid(False)
    table.setMinimumHeight(180)
    return table


class HomePage(QWidget):
    """首页信息看板。

    参数：
        navigate: 回调函数，接收模块 key，用于切换页面（暂保留，供后续扩展）。
    """

    def __init__(self, navigate=None, parent=None):
        super(HomePage, self).__init__(parent)
        self._navigate = navigate
        self._build_ui()
        self._load_data()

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
        subtitle = QLabel("系统信息一览")
        subtitle.setObjectName("pageSubTitle")
        outer.addWidget(title)
        outer.addWidget(subtitle)

        # ---- 系统概况 ----
        overview_card, overview_layout = _section_card("系统概况")
        self.overview_grid = _kv_grid([
            ("系统版本", "加载中……"),
            ("系统架构", "加载中……"),
        ])
        overview_layout.addLayout(self.overview_grid)
        outer.addWidget(overview_card)

        # ---- 磁盘占用 ----
        disk_card, disk_layout = _section_card("磁盘占用")
        self.disk_table = _make_table(
            ["文件系统", "容量", "已用", "可用", "占用率", "挂载点"])
        disk_layout.addWidget(self.disk_table)
        outer.addWidget(disk_card)

        # ---- 硬件信息 ----
        hw_card, hw_layout = _section_card("硬件信息")
        self.hw_grid = _kv_grid([
            ("CPU", "加载中……"),
            ("硬盘", "加载中……"),
            ("物理内存", "加载中……"),
        ])
        hw_layout.addLayout(self.hw_grid)
        outer.addWidget(hw_card)

        # ---- 进程信息 ----
        proc_card, proc_layout = _section_card("进程信息（内存占用前 10）")
        self.proc_table = _make_table(["用户", "PID", "内存占用%", "命令"])
        proc_layout.addWidget(self.proc_table)
        outer.addWidget(proc_card)

        outer.addStretch(1)

        # 整页布局：外层套 scroll
        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)

    # ------------------------------------------------------------------
    # 数据加载
    # ------------------------------------------------------------------

    def _load_data(self):
        """加载系统概况、磁盘、硬件、进程数据。"""
        self._load_overview()
        self._load_disk()
        self._load_hardware()
        self._load_processes()

    def _update_grid_rows(self, grid, rows):
        """更新键值网格的内容（按 label 匹配 value 标签）。"""
        values = dict(rows)
        for i in range(grid.rowCount()):
            label_item = grid.itemAtPosition(i, 0)
            value_item = grid.itemAtPosition(i, 1)
            if label_item and value_item:
                label_text = label_item.widget().text()
                if label_text in values:
                    value_item.widget().setText(values[label_text])

    def _load_overview(self):
        """加载系统概况（版本、架构）。"""
        version = "—"
        arch = "—"
        try:
            from modules import license_info as li
            info = li.get_serial_info()
            if "error" not in info:
                version = "{} {}".format(
                    info.get("dist_name", "—"),
                    info.get("milestone", "")).strip()
                arch = info.get("arch", "—")
        except Exception:
            pass
        self._update_grid_rows(self.overview_grid, [
            ("系统版本", version),
            ("系统架构", arch),
        ])

    def _load_disk(self):
        """加载磁盘占用表格。"""
        disks = []
        try:
            from modules import system_info as si
            disks = si.get_disk_usage()
        except Exception:
            disks = []

        self.disk_table.setRowCount(len(disks))
        for row, d in enumerate(disks):
            vals = [d["filesystem"], d["size"], d["used"],
                    d["avail"], d["percent"], d["mount"]]
            for col, v in enumerate(vals):
                self.disk_table.setItem(row, col, QTableWidgetItem(v))

    def _load_hardware(self):
        """加载硬件信息（CPU、硬盘、内存）。"""
        cpu_text = "—"
        disk_text = "—"
        mem_text = "—"
        try:
            from modules import system_info as si
            hw = si.get_hardware_info()

            cpu = hw.get("cpu", {})
            if cpu:
                model = cpu.get("model", "—")
                cores = cpu.get("cores", "")
                cpu_text = "{}（{} 核）".format(model, cores) if cores else model

            disks = hw.get("disks", [])
            if disks:
                disk_text = "，".join(
                    "{}（{}）".format(d["name"], d["size"]) for d in disks)

            mem_hw = hw.get("memory", {})
            if "error" in mem_hw:
                mem_text = mem_hw["error"]
            elif mem_hw:
                mem_text = "{} 条，共 {} GB".format(
                    mem_hw.get("count", 0), mem_hw.get("total_gb", 0))
        except Exception:
            pass

        self._update_grid_rows(self.hw_grid, [
            ("CPU", cpu_text),
            ("硬盘", disk_text),
            ("物理内存", mem_text),
        ])

    def _load_processes(self):
        """加载内存占用前 10 的进程表格。"""
        procs = []
        try:
            from modules import system_info as si
            procs = si.get_top_processes(10)
        except Exception:
            procs = []

        self.proc_table.setRowCount(len(procs))
        for row, p in enumerate(procs):
            vals = [p["user"], p["pid"], p["mem"] + "%", p["command"]]
            for col, v in enumerate(vals):
                self.proc_table.setItem(row, col, QTableWidgetItem(v))
