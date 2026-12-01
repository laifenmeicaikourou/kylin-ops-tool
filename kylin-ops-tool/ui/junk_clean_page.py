# -*- coding: utf-8 -*-
"""麒麟运维工具 - 垃圾清理页面。

展示可清理项（带勾选框 + 大小），用户勾选后清理。
清理走「移入回收站」，高风险动作二次确认。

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
    QMessageBox,
    QAbstractItemView,
)

from modules import junk_clean as jc


class JunkCleanPage(QWidget):
    """垃圾清理页面。"""

    def __init__(self, parent=None):
        super(JunkCleanPage, self).__init__(parent)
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

        # 标题
        header = QHBoxLayout()
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        title = QLabel("垃圾清理")
        title.setObjectName("pageTitle")
        subtitle = QLabel("电脑变卡变满？")
        subtitle.setObjectName("pageSubTitle")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)

        self.refresh_btn = QPushButton("重新扫描")
        self.refresh_btn.setObjectName("commonBtn")
        self.refresh_btn.setCursor(Qt.PointingHandCursor)
        self.refresh_btn.clicked.connect(self.refresh)

        header.addLayout(title_box)
        header.addStretch(1)
        header.addWidget(self.refresh_btn)
        outer.addLayout(header)

        # 汇总提示
        self.summary_label = QLabel("扫描中……")
        self.summary_label.setObjectName("pageSubTitle")
        outer.addWidget(self.summary_label)

        # 清理项表格
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["", "清理项", "类别", "大小"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self.table.setColumnWidth(0, 40)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.NoSelection)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.setMinimumHeight(300)
        outer.addWidget(self.table)

        # 按钮区
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        self.btn_clean = QPushButton("清理选中项")
        self.btn_clean.setObjectName("primaryBtn")
        self.btn_clean.setCursor(Qt.PointingHandCursor)
        self.btn_clean.clicked.connect(self._on_clean)

        self.btn_all = QPushButton("全选")
        self.btn_all.setObjectName("commonBtn")
        self.btn_all.setCursor(Qt.PointingHandCursor)
        self.btn_all.clicked.connect(lambda: self._set_all_checked(True))

        self.btn_none = QPushButton("全不选")
        self.btn_none.setObjectName("commonBtn")
        self.btn_none.setCursor(Qt.PointingHandCursor)
        self.btn_none.clicked.connect(lambda: self._set_all_checked(False))

        btn_row.addWidget(self.btn_clean)
        btn_row.addStretch(1)
        btn_row.addWidget(self.btn_all)
        btn_row.addWidget(self.btn_none)
        outer.addLayout(btn_row)

        # 安全提示
        hint = QLabel("提示：清理操作会「移入回收站」，可从回收站还原；"
                      "系统级缓存（软件包、日志）需管理员权限。")
        hint.setObjectName("hintText")
        hint.setWordWrap(True)
        outer.addWidget(hint)

        outer.addStretch(1)

        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)

    # ------------------------------------------------------------------
    # 扫描
    # ------------------------------------------------------------------

    def refresh(self):
        """重新扫描并刷新列表。"""
        self._items = jc.scan_junk()
        total = jc.get_total_size()

        self.summary_label.setText(
            "共发现 {} 类可清理项，合计约 {}".format(len(self._items), total))

        self.table.setRowCount(len(self._items))
        for row, item in enumerate(self._items):
            # 勾选框
            check_item = QTableWidgetItem()
            check_item.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            check_item.setCheckState(Qt.Checked)  # 默认勾选
            self.table.setItem(row, 0, check_item)

            self.table.setItem(row, 1, QTableWidgetItem(item["name"]))
            self.table.setItem(row, 2, QTableWidgetItem(item["category"]))
            self.table.setItem(row, 3, QTableWidgetItem(item["size"]))

    def _set_all_checked(self, checked):
        state = Qt.Checked if checked else Qt.Unchecked
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 0)
            if item:
                item.setCheckState(state)

    def _get_checked_ids(self):
        """获取勾选的清理项 id 列表。"""
        ids = []
        for row in range(self.table.rowCount()):
            check_item = self.table.item(row, 0)
            if check_item and check_item.checkState() == Qt.Checked:
                ids.append(self._items[row]["id"])
        return ids

    # ------------------------------------------------------------------
    # 清理
    # ------------------------------------------------------------------

    def _on_clean(self):
        checked_ids = self._get_checked_ids()
        if not checked_ids:
            QMessageBox.information(self, "提示", "请先勾选要清理的项目")
            return

        # 计算选中项的总大小
        total = 0.0
        for item in self._items:
            if item["id"] in checked_ids:
                total += item["size_bytes"]
        total_str = jc._bytes_to_human(total)

        # 二次确认
        reply = QMessageBox.question(
            self,
            "确认清理",
            "将清理 {} 个清理项，合计约 {}。\n\n"
            "清理内容会移入回收站（可还原），系统级缓存需管理员权限。\n"
            "是否继续？".format(len(checked_ids), total_str),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No)
        if reply != QMessageBox.Yes:
            return

        # 执行清理
        self.summary_label.setText("正在清理……")
        ok_count, fail_count, detail = jc.clean_items(checked_ids)

        # 展示结果
        msg = "清理完成：成功 {} 项，失败 {} 项\n\n{}".format(
            ok_count, fail_count, "\n".join(detail))
        QMessageBox.information(self, "清理结果", msg)

        # 刷新列表
        self.refresh()
