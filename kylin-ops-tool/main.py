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
from ui.system_check_page import SystemCheckPage
from ui.package_fix_page import PackageFixPage
from ui.license_info_page import LicenseInfoPage
from ui.junk_clean_page import JunkCleanPage
from ui.placeholder_page import create_module_pages


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("麒麟运维工具")
    app.setOrganizationName("kylin-ops-tool")

    apply_theme(app)

    window = MainWindow()

    # 注册首页（传入导航回调，供快捷入口跳转）
    window.register_page("home", HomePage(navigate=window.show_page))

    # 注册系统体检（真实页面）
    window.register_page("system_check", SystemCheckPage())

    # 注册软件包修复（真实页面）
    window.register_page("package_fix", PackageFixPage())

    # 注册授权信息（真实页面）
    window.register_page("license_info", LicenseInfoPage())

    # 注册垃圾清理（真实页面）
    window.register_page("junk_clean", JunkCleanPage())

    # 注册其余 4 个模块占位页
    for key, page in create_module_pages().items():
        if key in ("system_check", "package_fix", "license_info", "junk_clean"):
            continue  # 已用真实页面替换
        window.register_page(key, page)

    # 默认显示首页
    window.show_home()

    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
