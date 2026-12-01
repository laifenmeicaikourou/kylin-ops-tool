# -*- coding: utf-8 -*-
"""麒麟运维工具 - 网络修复页面。

展示连通检测、DNS、WiFi 诊断，提供 DNS 修复、网络重置、ping 工具。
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
    QLineEdit,
)

from modules import network_fix as nf


class NetworkFixPage(QWidget):
    """网络修复页面。"""

    def __init__(self, parent=None):
        super(NetworkFixPage, self).__init__(parent)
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
        title = QLabel("网络修复")
        title.setObjectName("pageTitle")
        subtitle = QLabel("上不了网？")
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

        # 连通检测卡片
        conn_card, conn_layout = self._card("连通检测")
        self.conn_label = QLabel("检测中……")
        self.conn_label.setObjectName("pageSubTitle")
        self.conn_label.setWordWrap(True)
        conn_layout.addWidget(self.conn_label)
        outer.addWidget(conn_card)

        # DNS 卡片
        dns_card, dns_layout = self._card("DNS 配置")
        self.dns_label = QLabel("检测中……")
        self.dns_label.setObjectName("pageSubTitle")
        self.dns_label.setWordWrap(True)
        dns_layout.addWidget(self.dns_label)

        self.btn_dns = QPushButton("设置公共 DNS")
        self.btn_dns.setObjectName("commonBtn")
        self.btn_dns.setCursor(Qt.PointingHandCursor)
        self.btn_dns.clicked.connect(self._on_fix_dns)
        dns_layout.addWidget(self.btn_dns, alignment=Qt.AlignLeft)
        outer.addWidget(dns_card)

        # WiFi 诊断卡片
        wifi_card, wifi_layout = self._card("WiFi 诊断")
        self.wifi_label = QLabel("检测中……")
        self.wifi_label.setObjectName("pageSubTitle")
        self.wifi_label.setWordWrap(True)
        wifi_layout.addWidget(self.wifi_label)
        outer.addWidget(wifi_card)

        # 网络重置 + ping 工具卡片
        reset_card, reset_layout = self._card("网络重置与诊断")
        reset_row = QHBoxLayout()
        self.btn_reset = QPushButton("重启网络服务")
        self.btn_reset.setObjectName("dangerBtn")
        self.btn_reset.setCursor(Qt.PointingHandCursor)
        self.btn_reset.clicked.connect(self._on_reset)
        reset_row.addWidget(self.btn_reset)
        reset_row.addStretch(1)
        reset_layout.addLayout(reset_row)

        # ping 工具
        ping_label = QLabel("ping 测试：")
        ping_label.setObjectName("pageSubTitle")
        reset_layout.addWidget(ping_label)

        ping_row = QHBoxLayout()
        self.ping_input = QLineEdit()
        self.ping_input.setPlaceholderText("输入域名或 IP，如 baidu.com")
        self.ping_input.returnPressed.connect(self._on_ping)
        self.btn_ping = QPushButton("测试")
        self.btn_ping.setObjectName("commonBtn")
        self.btn_ping.setCursor(Qt.PointingHandCursor)
        self.btn_ping.clicked.connect(self._on_ping)
        ping_row.addWidget(self.ping_input, 1)
        ping_row.addWidget(self.btn_ping)
        reset_layout.addLayout(ping_row)

        self.ping_result = QTextEdit()
        self.ping_result.setReadOnly(True)
        self.ping_result.setMinimumHeight(120)
        reset_layout.addWidget(self.ping_result)
        outer.addWidget(reset_card)

        outer.addStretch(1)

        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)

    def _card(self, title_text):
        """创建带标题的卡片。"""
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
        self._refresh_connectivity()
        self._refresh_dns()
        self._refresh_wifi()

    def _refresh_connectivity(self):
        r = nf.check_connectivity()
        lines = []
        lines.append("{} 外网：{}".format(
            "✓" if r["public_ok"] else "✗", "连通" if r["public_ok"] else "不通"))
        if r["gateway"]:
            lines.append("{} 内网网关（{}）：{}".format(
                "✓" if r["gateway_ok"] else "✗",
                r["gateway"],
                "连通" if r["gateway_ok"] else "不通"))
        else:
            lines.append("内网网关：未检测到")
        self.conn_label.setText("\n".join(lines))

    def _refresh_dns(self):
        d = nf.check_dns()
        if d["dns_servers"]:
            self.dns_label.setText("当前 DNS：{}".format(
                ", ".join(d["dns_servers"])))
        else:
            self.dns_label.setText("未检测到 DNS 配置")

    def _refresh_wifi(self):
        w = nf.check_wifi()
        status = "已连接" if w["wifi_connected"] else "未连接"
        self.wifi_label.setText("无线状态：{}".format(status))

    # ------------------------------------------------------------------
    # 动作
    # ------------------------------------------------------------------

    def _confirm(self, title, text):
        reply = QMessageBox.question(
            self, title, text,
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No)
        return reply == QMessageBox.Yes

    def _on_fix_dns(self):
        if not self._confirm(
                "设置公共 DNS",
                "将 DNS 设置为：223.5.5.5、114.114.114.114\n\n"
                "该操作需要管理员权限，可能影响网络解析。\n是否继续？"):
            return
        result = nf.fix_dns()
        if result.ok:
            QMessageBox.information(self, "成功", "公共 DNS 已设置")
        else:
            QMessageBox.warning(self, "失败", result.output)
        self._refresh_dns()

    def _on_reset(self):
        if not self._confirm(
                "重启网络服务",
                "将重启 NetworkManager 网络服务。\n\n"
                "重启期间网络会短暂中断。\n是否继续？"):
            return
        result = nf.reset_network()
        if result.ok:
            QMessageBox.information(self, "成功", "网络服务已重启")
        else:
            QMessageBox.warning(self, "失败", result.output)

    def _on_ping(self):
        host = self.ping_input.text().strip()
        if not host:
            return
        self.ping_result.setPlainText("正在测试 {} ……".format(host))
        ok, output = nf.ping_test(host)
        self.ping_result.setPlainText(output)
