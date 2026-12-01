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
from ui.placeholder_page import create_module_pages


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("麒麟运维工具")
    app.setOrganizationName("kylin-ops-tool")

    apply_theme(app)

    window = MainWindow()

    # 注册首页
    window.register_page("home", HomePage())

    # 注册 8 大模块占位页
    for key, page in create_module_pages().items():
        window.register_page(key, page)

    # 默认显示首页
    window.show_home()

    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
