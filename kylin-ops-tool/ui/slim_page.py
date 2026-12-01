# -*- coding: utf-8 -*-
"""麒麟运维工具 - 系统瘦身页面。

展示大文件列表（可勾选），用户勾选后移入回收站。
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

from modules import slim


class SlimPage(QWidget):
    """系统瘦身页面。"""

    def __init__(self, parent=None):
        super(SlimPage, self).__init__(parent)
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
        title = QLabel("系统瘦身")
        title.setObjectName("pageTitle")
        subtitle = QLabel("电脑空间不够？")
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

        # 汇总
        self.summary_label = QLabel("扫描中……")
        self.summary_label.setObjectName("pageSubTitle")
        outer.addWidget(self.summary_label)

        # 大文件表格
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["", "文件名", "大小", "路径"])
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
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

        # 提示
        hint = QLabel("提示：清理会将文件移入回收站（可还原），不会直接删除。")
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
        """重新扫描大文件。"""
        self._files = slim.scan_large_files()
        total = sum(f["size_bytes"] for f in self._files)
        self.summary_label.setText(
            "共发现 {} 个大文件（>100MB），合计约 {}".format(
                len(self._files), slim._bytes_to_human(total)))

        self.table.setRowCount(len(self._files))
        for row, f in enumerate(self._files):
            check_item = QTableWidgetItem()
            check_item.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            check_item.setCheckState(Qt.Unchecked)
            self.table.setItem(row, 0, check_item)

            self.table.setItem(row, 1, QTableWidgetItem(f["name"]))
            self.table.setItem(row, 2, QTableWidgetItem(f["size"]))
            self.table.setItem(row, 3, QTableWidgetItem(f["path"]))

    def _set_all_checked(self, checked):
        state = Qt.Checked if checked else Qt.Unchecked
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 0)
            if item:
                item.setCheckState(state)

    def _get_checked_paths(self):
        paths = []
        for row in range(self.table.rowCount()):
            check_item = self.table.item(row, 0)
            if check_item and check_item.checkState() == Qt.Checked:
                paths.append(self._files[row]["path"])
        return paths

    # ------------------------------------------------------------------
    # 清理
    # ------------------------------------------------------------------

    def _on_clean(self):
        paths = self._get_checked_paths()
        if not paths:
            QMessageBox.information(self, "提示", "请先勾选要清理的大文件")
            return

        reply = QMessageBox.question(
            self,
            "确认清理",
            "将把 {} 个大文件移入回收站（可还原）。\n\n是否继续？".format(
                len(paths)),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No)
        if reply != QMessageBox.Yes:
            return

        ok_count, fail_count, detail = slim.clean_files(paths)
        msg = "清理完成：成功 {} 个，失败 {} 个\n\n{}".format(
            ok_count, fail_count, "\n".join(detail))
        QMessageBox.information(self, "清理结果", msg)
        self.refresh()
