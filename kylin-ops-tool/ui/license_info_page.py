# -*- coding: utf-8 -*-
"""麒麟运维工具 - 授权信息页面。

展示：序列号、系统版本、激活状态、服务周期/到期提醒、疑难排查。
注册码查看需提权，做二次确认。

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
)

from app.theme import COLOR_SUCCESS, COLOR_DANGER, COLOR_WARNING
from modules import license_info as li


class LicenseInfoPage(QWidget):
    """授权信息页面。"""

    def __init__(self, parent=None):
        super(LicenseInfoPage, self).__init__(parent)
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
        title = QLabel("授权信息")
        title.setObjectName("pageTitle")
        subtitle = QLabel("系统激活了吗？")
        subtitle.setObjectName("pageSubTitle")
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

        # 信息展示区（卡片）
        info_card = QFrame()
        info_card.setObjectName("card")
        info_layout = QVBoxLayout(info_card)
        info_layout.setContentsMargins(20, 16, 20, 16)
        info_layout.setSpacing(10)

        self.info_label = QLabel("检测中……")
        self.info_label.setObjectName("pageSubTitle")
        self.info_label.setWordWrap(True)
        self.info_label.setTextFormat(Qt.RichText)
        info_layout.addWidget(self.info_label)

        # 到期提醒（醒目提示）
        self.expiry_label = QLabel("")
        self.expiry_label.setWordWrap(True)
        self.expiry_label.setTextFormat(Qt.RichText)
        info_layout.addWidget(self.expiry_label)

        outer.addWidget(info_card)

        # 按钮区
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        self.btn_register = QPushButton("查看注册码（需授权）")
        self.btn_register.setObjectName("primaryBtn")
        self.btn_register.setCursor(Qt.PointingHandCursor)
        self.btn_register.clicked.connect(self._on_register)

        self.btn_diagnose = QPushButton("激活疑难排查")
        self.btn_diagnose.setObjectName("commonBtn")
        self.btn_diagnose.setCursor(Qt.PointingHandCursor)
        self.btn_diagnose.clicked.connect(self._on_diagnose)

        btn_row.addWidget(self.btn_register)
        btn_row.addWidget(self.btn_diagnose)
        btn_row.addStretch(1)
        outer.addLayout(btn_row)

        outer.addStretch(1)

        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)

    # ------------------------------------------------------------------
    # 刷新
    # ------------------------------------------------------------------

    def refresh(self):
        """刷新授权信息。"""
        self._refresh_basic_info()
        self._refresh_expiry()

    def _refresh_basic_info(self):
        info = li.get_serial_info()
        status = li.get_activation_status()
        period = li.get_service_period()

        lines = []
        lines.append("<b>系统版本</b>：{} {}".format(
            info.get("dist_name", "—"), info.get("milestone", "")))
        lines.append("<b>架构</b>：{}".format(info.get("arch", "—")))
        lines.append("<b>序列号</b>：{}".format(info.get("serial", "—")))

        # 激活状态
        if status.get("activated"):
            act_color = COLOR_SUCCESS
            act_text = "已激活"
        else:
            act_color = COLOR_DANGER
            act_text = "未激活"
        lines.append("<b>激活状态</b>：<span style='color:{}'>{}</span>".format(
            act_color, act_text))
        if status.get("message"):
            lines.append("<span style='color:#888'>　{}</span>".format(
                status["message"]))

        # 服务周期
        lines.append("<b>服务周期</b>：{}".format(period.get("term", "—")))

        self.info_label.setText("<br>".join(lines))

    def _refresh_expiry(self):
        expiry = li.check_expiry_warning()
        days = expiry.get("days_left")

        if days is None:
            self.expiry_label.setText(
                "<span style='color:#888'>服务周期：{}</span>".format(
                    expiry.get("message", "未知")))
        elif expiry.get("warning"):
            self.expiry_label.setText(
                "<span style='color:{};font-size:15px;font-weight:bold'>⚠ 服务周期临近结束，剩余 {} 天，请及时续期</span>".format(
                    COLOR_WARNING, days))
        elif days < 0:
            self.expiry_label.setText(
                "<span style='color:{};font-size:15px;font-weight:bold'>✗ 服务周期已过期 {} 天</span>".format(
                    COLOR_DANGER, abs(days)))
        else:
            self.expiry_label.setText(
                "<span style='color:{}'>服务周期剩余 {} 天</span>".format(
                    COLOR_SUCCESS, days))

    # ------------------------------------------------------------------
    # 动作
    # ------------------------------------------------------------------

    def _on_register(self):
        if not self._confirm(
                "查看注册码",
                "将执行命令：\n\n    kylin_gen_register\n\n"
                "该操作需要管理员权限。\n是否继续？"):
            return
        result = li.get_register_code()
        if result.ok:
            QMessageBox.information(self, "注册码", result.stdout.strip())
        else:
            QMessageBox.warning(self, "获取失败",
                                result.stderr.strip() or result.stdout.strip())

    def _on_diagnose(self):
        issues = li.check_activation_issues()
        lines = ["激活疑难排查结果：", ""]
        for it in issues:
            mark = "⚠" if it["exists"] else "✓"
            lines.append("{} {}：{}".format(mark, it["issue"], it["detail"]))
        QMessageBox.information(self, "疑难排查", "\n".join(lines))

    def _confirm(self, title, text):
        reply = QMessageBox.question(
            self, title, text,
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No)
        return reply == QMessageBox.Yes
