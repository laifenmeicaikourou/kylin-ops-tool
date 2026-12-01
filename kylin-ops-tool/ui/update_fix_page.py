# -*- coding: utf-8 -*-
"""麒麟运维工具 - 更新修复页面。

展示软件源检测、更新重试、更新日志分析。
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

from modules import update_fix as uf


class UpdateFixPage(QWidget):
    """更新修复页面。"""

    def __init__(self, parent=None):
        super(UpdateFixPage, self).__init__(parent)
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
        title = QLabel("更新修复")
        title.setObjectName("pageTitle")
        subtitle = QLabel("系统更新失败了？")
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

        # 软件源卡片
        src_card, src_layout = self._card("软件源检测")
        self.src_label = QLabel("检测中……")
        self.src_label.setObjectName("pageSubTitle")
        self.src_label.setWordWrap(True)
        src_layout.addWidget(self.src_label)
        outer.addWidget(src_card)

        # 更新日志分析卡片
        log_card, log_layout = self._card("更新日志分析")
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMinimumHeight(160)
        log_layout.addWidget(self.log_text)
        outer.addWidget(log_card)

        # 更新重试按钮
        btn_row = QHBoxLayout()
        self.btn_retry = QPushButton("重新执行系统更新")
        self.btn_retry.setObjectName("primaryBtn")
        self.btn_retry.setCursor(Qt.PointingHandCursor)
        self.btn_retry.clicked.connect(self._on_retry)
        btn_row.addWidget(self.btn_retry)
        btn_row.addStretch(1)
        outer.addLayout(btn_row)

        # 操作提示
        self.op_label = QLabel("")
        self.op_label.setObjectName("pageSubTitle")
        self.op_label.setWordWrap(True)
        outer.addWidget(self.op_label)

        # 风险提示
        hint = QLabel("提示：更新操作需管理员权限，执行前会再次确认；更新过程可能持续较长时间。")
        hint.setObjectName("hintText")
        hint.setWordWrap(True)
        outer.addWidget(hint)

        outer.addStretch(1)

        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)

    def _card(self, title_text):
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

    # ------------------------------------------------------------------
    # 刷新
    # ------------------------------------------------------------------

    def refresh(self):
        self._refresh_sources()
        self._refresh_log()

    def _refresh_sources(self):
        s = uf.check_sources()
        if s["has_sources"]:
            self.src_label.setText("✓ 已配置软件源，共 {} 条".format(
                len(s["sources"])))
        else:
            self.src_label.setText("⚠ 未检测到软件源配置")

    def _refresh_log(self):
        r = uf.analyze_update_log()
        lines = []
        if r["errors"]:
            lines.append("检测到 {} 条可能的错误信息：".format(len(r["errors"])))
            for e in r["errors"][:20]:
                lines.append("  - {}".format(e))
        else:
            lines.append("未检测到明显的更新错误")
        lines.append("")
        lines.append("===== 更新历史（尾部）=====")
        lines.append(r["history_tail"])
        self.log_text.setPlainText("\n".join(lines))

    # ------------------------------------------------------------------
    # 动作
    # ------------------------------------------------------------------

    def _on_retry(self):
        reply = QMessageBox.question(
            self,
            "重新执行系统更新",
            "将依次执行：\n\n"
            "    1. apt-get update\n"
            "    2. apt-get upgrade -y\n\n"
            "该操作需要管理员权限，更新过程可能持续较长时间。\n是否继续？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No)
        if reply != QMessageBox.Yes:
            return

        self.op_label.setText("正在更新……")
        steps = uf.retry_update()
        lines = []
        for name, result in steps:
            mark = "✓" if result.ok else "✗"
            lines.append("{} {}".format(mark, name))
            if not result.ok:
                lines.append("    错误：{}".format(result.output[:200]))
        self.op_label.setText("\n".join(lines))
        self._refresh_log()
