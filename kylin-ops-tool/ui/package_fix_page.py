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

from app.theme import COLOR_TEXT_SUB, COLOR_SUCCESS, COLOR_DANGER, COLOR_WARNING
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
        outer.setContentsMargins(28, 24, 28, 24)
        outer.setSpacing(16)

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

        # 检测结果区
        self.status_label = QLabel("检测中……")
        self.status_label.setObjectName("pageSubTitle")
        self.status_label.setWordWrap(True)
        outer.addWidget(self.status_label)

        # 详情输出框
        self.detail_text = QTextEdit()
        self.detail_text.setReadOnly(True)
        self.detail_text.setMinimumHeight(180)
        outer.addWidget(self.detail_text)

        # 修复按钮区
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        self.btn_dpkg = QPushButton("修复 dpkg 依赖中断")
        self.btn_dpkg.setObjectName("commonBtn")
        self.btn_dpkg.setCursor(Qt.PointingHandCursor)
        self.btn_dpkg.clicked.connect(self._on_fix_dpkg)

        self.btn_apt = QPushButton("一键修复（三板斧）")
        self.btn_apt.setObjectName("commonBtn")
        self.btn_apt.setCursor(Qt.PointingHandCursor)
        self.btn_apt.clicked.connect(self._on_fix_apt)

        self.btn_update = QPushButton("刷新软件源（诊断源可用性）")
        self.btn_update.setObjectName("commonBtn")
        self.btn_update.setCursor(Qt.PointingHandCursor)
        self.btn_update.clicked.connect(self._on_fix_update)

        btn_row.addWidget(self.btn_dpkg)
        btn_row.addWidget(self.btn_apt)
        btn_row.addWidget(self.btn_update)
        outer.addLayout(btn_row)

        # 风险提示
        warning = QLabel("提示：以上修复操作均需管理员权限，执行前会再次确认。"
                         "修复操作会改动系统软件包，请确认数据已备份。")
        warning.setObjectName("pageSubTitle")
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
        self._check_result = {}
        self._do_detect()

    def _do_detect(self):
        broken = pf.check_dpkg_broken()
        lock = pf.check_lock()
        sources = pf.check_sources()

        self._check_result = {
            "broken": broken,
            "lock": lock,
            "sources": sources,
        }

        # 组装状态文字
        lines = []
        if broken["broken"]:
            lines.append("⚠ dpkg 存在依赖中断，共 {} 项，建议修复".format(len(broken["details"])))
        else:
            lines.append("✓ dpkg 依赖正常，无中断")

        if lock["locked"]:
            lines.append("⚠ 软件包管理存在锁占用：{}".format(", ".join(lock["locks"])))
        else:
            lines.append("✓ 软件包管理无锁占用")

        if sources["has_sources"]:
            lines.append("✓ 已配置软件源，共 {} 条".format(len(sources["sources"])))
        else:
            lines.append("⚠ 未检测到软件源配置")

        self.status_label.setText("\n".join(lines))

        # 详情输出
        detail_lines = []
        detail_lines.append("===== dpkg 中断详情 =====")
        if broken["details"]:
            detail_lines.extend(broken["details"])
        else:
            detail_lines.append("（无）")
        detail_lines.append("")
        detail_lines.append("===== 软件源配置 =====")
        if sources["sources"]:
            detail_lines.extend(sources["sources"])
        else:
            detail_lines.append("（无）")
        self.detail_text.setPlainText("\n".join(detail_lines))

    # ------------------------------------------------------------------
    # 修复动作（二次确认）
    # ------------------------------------------------------------------

    def _confirm(self, title, text):
        """弹出二次确认框，返回是否确认。"""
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
        self.status_label.setText("正在修复 dpkg 依赖中断……")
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
        self.status_label.setText("正在执行修复三板斧……")
        steps = pf.fix_apt_three_axes()
        lines = []
        for name, result in steps:
            mark = "✓" if result.ok else "✗"
            lines.append("{} {}".format(mark, name))
            if not result.ok:
                lines.append("    错误：{}".format(
                    result.stderr.strip() or result.stdout.strip()))
        self.status_label.setText("\n".join(lines))

    def _on_fix_update(self):
        if not self._confirm(
                "刷新软件源",
                "将执行命令：\n\n    apt-get update\n\n"
                "用于刷新软件源并诊断源是否可用，需要管理员权限。\n是否继续？"):
            return
        self.status_label.setText("正在刷新软件源……")
        result = pf.fix_sources_gpg()
        self._show_fix_result("软件源刷新", result)

    def _show_fix_result(self, name, result):
        """展示修复结果。"""
        if result.ok:
            self.status_label.setText("✓ {} 执行成功".format(name))
        else:
            self.status_label.setText("✗ {} 执行失败：{}".format(
                name, result.stderr.strip() or result.stdout.strip()))
