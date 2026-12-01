# -*- coding: utf-8 -*-
"""麒麟运维工具 - 日志与巡检页面。

展示一键体检结果、系统信息、日志，支持导出诊断包。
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
    QMessageBox,
    QTextEdit,
    QTabWidget,
)

from modules import log_inspect as li


class LogInspectPage(QWidget):
    """日志与巡检页面。"""

    def __init__(self, parent=None):
        super(LogInspectPage, self).__init__(parent)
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
        title = QLabel("日志与巡检")
        title.setObjectName("pageTitle")
        subtitle = QLabel("帮我看下系统状态")
        subtitle.setObjectName("pageSubTitle")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)

        self.refresh_btn = QPushButton("重新巡检")
        self.refresh_btn.setObjectName("commonBtn")
        self.refresh_btn.setCursor(Qt.PointingHandCursor)
        self.refresh_btn.clicked.connect(self.refresh)

        self.export_btn = QPushButton("导出诊断包")
        self.export_btn.setObjectName("primaryBtn")
        self.export_btn.setCursor(Qt.PointingHandCursor)
        self.export_btn.clicked.connect(self._on_export)

        header.addLayout(title_box)
        header.addStretch(1)
        header.addWidget(self.refresh_btn)
        header.addWidget(self.export_btn)
        outer.addLayout(header)

        # 标签页：巡检结果 / 系统信息 / 日志
        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_check_tab(), "巡检结果")
        self.tabs.addTab(self._build_info_tab(), "系统信息")
        self.tabs.addTab(self._build_log_tab(), "日志")
        outer.addWidget(self.tabs)

        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)

    def _build_check_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)
        self.check_box = QVBoxLayout()
        self.check_box.setSpacing(6)
        layout.addLayout(self.check_box)
        layout.addStretch(1)
        return w

    def _build_info_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(16, 16, 16, 16)
        self.info_text = QTextEdit()
        self.info_text.setReadOnly(True)
        layout.addWidget(self.info_text)
        return w

    def _build_log_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(16, 16, 16, 16)
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        layout.addWidget(self.log_text)
        return w

    # ------------------------------------------------------------------
    # 刷新
    # ------------------------------------------------------------------

    def refresh(self):
        """执行巡检并刷新。"""
        self._refresh_check()
        self._refresh_info()
        self._refresh_logs()

    def _clear_layout(self, layout):
        """清空布局中的控件。"""
        while layout.count():
            item = layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

    def _refresh_check(self):
        self._clear_layout(self.check_box)
        results = li.run_health_check()
        for name, ok, detail in results:
            label = QLabel("{}  {}：{}".format(
                "✓" if ok else "⚠", name, detail))
            label.setObjectName("statusGood" if ok else "statusWarn")
            label.setWordWrap(True)
            self.check_box.addWidget(label)

    def _refresh_info(self):
        info = li.collect_system_info()
        lines = []
        for k, v in info.items():
            lines.append("{}：{}".format(k, v))
        self.info_text.setPlainText("\n".join(lines))

    def _refresh_logs(self):
        logs = li.collect_logs()
        lines = []
        for name, content in logs.items():
            lines.append("===== {} =====".format(name))
            lines.append(content)
            lines.append("")
        self.log_text.setPlainText("\n".join(lines))

    # ------------------------------------------------------------------
    # 导出
    # ------------------------------------------------------------------

    def _on_export(self):
        ok, path, msg = li.export_diagnostic()
        if ok:
            QMessageBox.information(
                self, "导出成功",
                "诊断包已导出到：\n{}".format(path))
        else:
            QMessageBox.warning(self, "导出失败", msg)
