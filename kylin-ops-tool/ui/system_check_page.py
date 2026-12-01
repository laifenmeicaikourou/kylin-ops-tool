# -*- coding: utf-8 -*-
"""麒麟运维工具 - 系统体检页面。

展示 4 个子功能的结果：磁盘占用、内存/进程、硬件信息、开机启动项。
所有子功能均为只读查询，不修改系统。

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
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QTabWidget,
)

from app.theme import COLOR_TEXT_SUB, COLOR_PRIMARY
from modules import system_check as sc


class SystemCheckPage(QWidget):
    """系统体检页面。"""

    def __init__(self, parent=None):
        super(SystemCheckPage, self).__init__(parent)
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        container = QWidget()
        scroll.setWidget(container)

        outer = QVBoxLayout(container)
        outer.setContentsMargins(32, 28, 32, 28)
        outer.setSpacing(18)

        # 标题 + 刷新按钮
        header = QHBoxLayout()
        title = QLabel("系统体检")
        title.setObjectName("pageTitle")
        subtitle = QLabel("电脑状态怎么样？")
        subtitle.setObjectName("pageSubTitle")

        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        title_box.addWidget(title)
        title_box.addWidget(subtitle)

        self.refresh_btn = QPushButton("刷新")
        self.refresh_btn.setObjectName("commonBtn")
        self.refresh_btn.setCursor(Qt.PointingHandCursor)
        self.refresh_btn.clicked.connect(self.refresh)

        header.addLayout(title_box)
        header.addStretch(1)
        header.addWidget(self.refresh_btn)
        outer.addLayout(header)

        # 标签页容器
        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_disk_tab(), "磁盘占用")
        self.tabs.addTab(self._build_memory_tab(), "内存/进程")
        self.tabs.addTab(self._build_hardware_tab(), "硬件信息")
        self.tabs.addTab(self._build_startup_tab(), "开机启动项")
        outer.addWidget(self.tabs)

        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)

    # ------------------------------------------------------------------
    # 各标签页
    # ------------------------------------------------------------------

    def _make_table(self, headers):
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
        table.setMinimumHeight(220)
        return table

    def _build_disk_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(12, 12, 12, 12)
        self.disk_table = self._make_table(
            ["文件系统", "容量", "已用", "可用", "占用率", "挂载点"])
        layout.addWidget(self.disk_table)
        return w

    def _build_memory_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(12, 12, 12, 12)

        self.mem_label = QLabel("—")
        self.mem_label.setObjectName("metricValue")
        layout.addWidget(self.mem_label)

        tip = QLabel("内存占用前 10 进程：")
        tip.setObjectName("pageSubTitle")
        layout.addWidget(tip)

        self.proc_table = self._make_table(["用户", "PID", "内存占用%", "命令"])
        layout.addWidget(self.proc_table)
        return w

    def _build_hardware_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(12, 12, 12, 12)
        self.hw_label = QLabel("—")
        self.hw_label.setWordWrap(True)
        self.hw_label.setObjectName("pageSubTitle")
        layout.addWidget(self.hw_label)
        layout.addStretch(1)
        return w

    def _build_startup_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(12, 12, 12, 12)
        self.startup_table = self._make_table(["启动项名称", "来源", "路径"])
        layout.addWidget(self.startup_table)

        hint = QLabel("提示：禁用启动项为高风险操作，后续版本提供（将走备份 + 二次确认）。")
        hint.setObjectName("pageSubTitle")
        layout.addWidget(hint)
        return w

    # ------------------------------------------------------------------
    # 数据刷新
    # ------------------------------------------------------------------

    def refresh(self):
        """刷新所有子功能数据。"""
        self._refresh_disk()
        self._refresh_memory()
        self._refresh_hardware()
        self._refresh_startup()

    def _refresh_disk(self):
        disks = sc.get_disk_usage()
        self.disk_table.setRowCount(len(disks))
        for row, d in enumerate(disks):
            vals = [d["filesystem"], d["size"], d["used"],
                    d["avail"], d["percent"], d["mount"]]
            for col, v in enumerate(vals):
                self.disk_table.setItem(row, col, QTableWidgetItem(v))

    def _refresh_memory(self):
        mem = sc.get_memory_usage()
        if mem:
            total = mem.get("total", "—")
            used = mem.get("used", "—")
            avail = mem.get("available", "—")
            self.mem_label.setText(
                "内存总计 {}　已用 {}　可用 {}".format(total, used, avail))
        else:
            self.mem_label.setText("内存信息获取失败")

        procs = sc.get_top_processes(10)
        self.proc_table.setRowCount(len(procs))
        for row, p in enumerate(procs):
            vals = [p["user"], p["pid"], p["mem"], p["command"]]
            for col, v in enumerate(vals):
                self.proc_table.setItem(row, col, QTableWidgetItem(v))

    def _refresh_hardware(self):
        hw = sc.get_hardware_info()
        lines = []

        cpu = hw.get("cpu", {})
        if cpu:
            model = cpu.get("model", "—")
            cores = cpu.get("cores", "—")
            arch = cpu.get("arch", "—")
            lines.append("CPU：{}（{}）".format(model, arch))
            lines.append("CPU 核心：{}".format(cores))
        else:
            lines.append("CPU：获取失败")

        disks = hw.get("disks", [])
        if disks:
            disk_desc = "，".join("{}（{}）".format(d["name"], d["size"]) for d in disks)
            lines.append("硬盘：{}".format(disk_desc))
        else:
            lines.append("硬盘：获取失败")

        mem_hw = hw.get("memory", {})
        if "error" in mem_hw:
            lines.append("物理内存：{}".format(mem_hw["error"]))
        elif mem_hw:
            lines.append("物理内存：{} 条，共 {} GB".format(
                mem_hw.get("count", 0), mem_hw.get("total_gb", 0)))

        self.hw_label.setText("\n".join(lines))

    def _refresh_startup(self):
        items = sc.get_startup_items()
        self.startup_table.setRowCount(len(items))
        source_map = {"user": "用户", "system": "系统"}
        for row, it in enumerate(items):
            vals = [it["name"], source_map.get(it["source"], it["source"]), it["path"]]
            for col, v in enumerate(vals):
                self.startup_table.setItem(row, col, QTableWidgetItem(v))
