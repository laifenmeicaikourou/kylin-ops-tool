# -*- coding: utf-8 -*-
"""麒麟运维工具 - 软件包修复页面。

展示检测结果（dpkg 中断、锁状态、软件源），并提供修复按钮。
修复为高风险动作，执行前弹二次确认框。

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
)

from modules import package_fix as pf


class PackageFixPage(QWidget):
    """软件包修复页面。"""

    def __init__(self, parent=None):
        super(PackageFixPage, self).__init__(parent)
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
        title = QLabel("软件包修复")
        title.setObjectName("pageTitle")
        subtitle = QLabel("装软件装不上？")
        subtitle.setObjectName("pageSubTitle")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)

        self.refresh_btn = QPushButton("重新检测")
        self.refresh_btn.setObjectName("commonBtn")
        self.refresh_btn.setCursor(Qt.PointingHandCursor)
        self.refresh_btn.clicked.connect(self.refresh)

        header.addLayout(title_box)
        header.addStretch(1)
        header.addWidget(self.refresh_btn)
        outer.addLayout(header)

        # 检测结果卡片
        status_card = QFrame()
        status_card.setObjectName("card")
        status_layout = QVBoxLayout(status_card)
        status_layout.setContentsMargins(20, 16, 20, 16)
        status_layout.setSpacing(10)

        status_title = QLabel("检测结果")
        status_title.setObjectName("sectionTitle")
        status_layout.addWidget(status_title)

        self.status_dpkg = QLabel("检测中……")
        self.status_dpkg.setObjectName("statusGood")
        self.status_lock = QLabel("检测中……")
        self.status_lock.setObjectName("statusGood")
        self.status_sources = QLabel("检测中……")
        self.status_sources.setObjectName("statusGood")

        status_layout.addWidget(self.status_dpkg)
        status_layout.addWidget(self.status_lock)
        status_layout.addWidget(self.status_sources)
        outer.addWidget(status_card)

        # 操作提示
        self.op_label = QLabel("")
        self.op_label.setObjectName("pageSubTitle")
        self.op_label.setWordWrap(True)
        outer.addWidget(self.op_label)

        # 详情输出框
        self.detail_text = QTextEdit()
        self.detail_text.setReadOnly(True)
        self.detail_text.setMinimumHeight(160)
        outer.addWidget(self.detail_text)

        # 修复按钮区
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        self.btn_apt = QPushButton("一键修复（三板斧）")
        self.btn_apt.setObjectName("primaryBtn")
        self.btn_apt.setCursor(Qt.PointingHandCursor)
        self.btn_apt.clicked.connect(self._on_fix_apt)

        self.btn_dpkg = QPushButton("修复 dpkg 中断")
        self.btn_dpkg.setObjectName("commonBtn")
        self.btn_dpkg.setCursor(Qt.PointingHandCursor)
        self.btn_dpkg.clicked.connect(self._on_fix_dpkg)

        self.btn_update = QPushButton("刷新软件源")
        self.btn_update.setObjectName("commonBtn")
        self.btn_update.setCursor(Qt.PointingHandCursor)
        self.btn_update.clicked.connect(self._on_fix_update)

        btn_row.addWidget(self.btn_apt)
        btn_row.addWidget(self.btn_dpkg)
        btn_row.addWidget(self.btn_update)
        btn_row.addStretch(1)
        outer.addLayout(btn_row)

        # 风险提示
        warning = QLabel("提示：以上修复操作均需管理员权限，执行前会再次确认。"
                         "修复操作会改动系统软件包，请确认数据已备份。")
        warning.setObjectName("hintText")
        warning.setWordWrap(True)
        outer.addWidget(warning)

        outer.addStretch(1)

        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)

    # ------------------------------------------------------------------
    # 检测
    # ------------------------------------------------------------------

    def refresh(self):
        """重新检测并刷新结果。"""
        self._do_detect()

    def _set_status(self, label, ok, text):
        """设置状态标签的样式与文字。"""
        label.setText(text)
        label.setObjectName("statusGood" if ok else "statusWarn")
        # 重新应用样式
        label.style().unpolish(label)
        label.style().polish(label)

    def _do_detect(self):
        broken = pf.check_dpkg_broken()
        lock = pf.check_lock()
        sources = pf.check_sources()

        self._check_result = {
            "broken": broken,
            "lock": lock,
            "sources": sources,
        }

        # dpkg 状态
        if broken["broken"]:
            self._set_status(self.status_dpkg, False,
                             "⚠ dpkg 存在依赖中断，共 {} 项，建议修复".format(
                                 len(broken["details"])))
        else:
            self._set_status(self.status_dpkg, True,
                             "✓ dpkg 依赖正常，无中断")

        # 锁状态
        if lock["locked"]:
            self._set_status(self.status_lock, False,
                             "⚠ 软件包管理存在锁占用：{}".format(
                                 ", ".join(lock["locks"])))
        else:
            self._set_status(self.status_lock, True,
                             "✓ 软件包管理无锁占用")

        # 软件源状态
        if sources["has_sources"]:
            self._set_status(self.status_sources, True,
                             "✓ 已配置软件源，共 {} 条".format(
                                 len(sources["sources"])))
        else:
            self._set_status(self.status_sources, False,
                             "⚠ 未检测到软件源配置")

        # 详情输出
        detail_lines = ["===== dpkg 中断详情 ====="]
        detail_lines.extend(broken["details"] if broken["details"] else ["（无）"])
        detail_lines.append("")
        detail_lines.append("===== 软件源配置 =====")
        detail_lines.extend(sources["sources"] if sources["sources"] else ["（无）"])
        self.detail_text.setPlainText("\n".join(detail_lines))

    # ------------------------------------------------------------------
    # 修复动作（二次确认）
    # ------------------------------------------------------------------

    def _confirm(self, title, text):
        reply = QMessageBox.question(
            self, title, text,
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No)
        return reply == QMessageBox.Yes

    def _on_fix_dpkg(self):
        if not self._confirm(
                "修复 dpkg 依赖中断",
                "将执行命令：\n\n    dpkg --configure -a\n\n"
                "该操作需要管理员权限，会尝试修复未配置完成的软件包。\n是否继续？"):
            return
        self.op_label.setText("正在修复 dpkg 依赖中断……")
        result = pf.fix_dpkg()
        self._show_fix_result("dpkg 修复", result)

    def _on_fix_apt(self):
        if not self._confirm(
                "一键修复（三板斧）",
                "将依次执行：\n\n"
                "    1. apt-get install -f\n"
                "    2. dpkg --configure -a\n"
                "    3. apt autoremove\n\n"
                "该操作需要管理员权限，会改动系统软件包。\n是否继续？"):
            return
        self.op_label.setText("正在执行修复三板斧……")
        steps = pf.fix_apt_three_axes()
        lines = []
        for name, result in steps:
            mark = "✓" if result.ok else "✗"
            lines.append("{} {}".format(mark, name))
            if not result.ok:
                lines.append("    错误：{}".format(
                    result.stderr.strip() or result.stdout.strip()))
        self.op_label.setText("\n".join(lines))

    def _on_fix_update(self):
        if not self._confirm(
                "刷新软件源",
                "将执行命令：\n\n    apt-get update\n\n"
                "用于刷新软件源并诊断源是否可用，需要管理员权限。\n是否继续？"):
            return
        self.op_label.setText("正在刷新软件源……")
        result = pf.fix_sources_gpg()
        self._show_fix_result("软件源刷新", result)

    def _show_fix_result(self, name, result):
        if result.ok:
            self.op_label.setText("✓ {} 执行成功".format(name))
        else:
            self.op_label.setText("✗ {} 执行失败：{}".format(
                name, result.stderr.strip() or result.stdout.strip()))
