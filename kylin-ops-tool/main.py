# -*- coding: utf-8 -*-
"""麒麟运维工具 - 程序入口。

启动 QApplication，装配主窗口与各页面。

注意：本文件须兼容 Python 3.8。
"""

import sys

from PySide6.QtWidgets import QApplication

from app.theme import apply_theme
from app.main_window import MainWindow
from ui.home_page import HomePage
from ui.package_fix_page import PackageFixPage
from ui.license_info_page import LicenseInfoPage
from ui.junk_clean_page import JunkCleanPage
from ui.slim_page import SlimPage
from ui.log_inspect_page import LogInspectPage
from ui.network_fix_page import NetworkFixPage
from ui.update_fix_page import UpdateFixPage


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("麒麟运维工具")
    app.setOrganizationName("kylin-ops-tool")

    apply_theme(app)

    window = MainWindow()

    # 注册首页（传入导航回调，供快捷入口跳转）
    window.register_page("home", HomePage(navigate=window.show_page))

    # 注册软件包修复
    window.register_page("package_fix", PackageFixPage())

    # 注册授权信息
    window.register_page("license_info", LicenseInfoPage())

    # 注册垃圾清理
    window.register_page("junk_clean", JunkCleanPage())

    # 注册系统瘦身
    window.register_page("slim", SlimPage())

    # 注册日志与巡检
    window.register_page("log_inspect", LogInspectPage())

    # 注册网络修复
    window.register_page("network_fix", NetworkFixPage())

    # 注册更新修复
    window.register_page("update_fix", UpdateFixPage())

    # 默认显示首页
    window.show_home()

    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
