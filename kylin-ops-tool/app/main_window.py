# -*- coding: utf-8 -*-
"""麒麟运维工具 - 主窗口。

采用「侧边栏导航式」布局：
- 左侧：应用标题 + 9 个导航按钮（首页 + 8 大模块）
- 右侧：QStackedWidget 内容区，随导航切换页面

注意：本文件须兼容 Python 3.8。
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QMainWindow,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QButtonGroup,
    QStackedWidget,
)

# 导航项定义：(标识 key, 显示名)
# 顺序严格遵循设计文档：首页 + 系统体检、软件包修复、授权信息、垃圾清理、
# 系统瘦身、日志与巡检、网络修复、更新修复
NAV_ITEMS = [
    ("home", "首页"),
    ("system_check", "系统体检"),
    ("package_fix", "软件包修复"),
    ("license_info", "授权信息"),
    ("junk_clean", "垃圾清理"),
    ("slim", "系统瘦身"),
    ("log_inspect", "日志与巡检"),
    ("network_fix", "网络修复"),
    ("update_fix", "更新修复"),
]


class MainWindow(QMainWindow):
    """应用主窗口。"""

    def __init__(self):
        super(MainWindow, self).__init__()
        self.setWindowTitle("麒麟运维工具")
        self.resize(1080, 700)
        self.setMinimumSize(960, 620)

        self._pages = {}        # key -> QWidget 页面
        self._nav_buttons = {}  # key -> QPushButton

        self._build_ui()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # 左侧侧边栏
        sidebar = self._build_sidebar()
        sidebar.setFixedWidth(210)

        # 右侧内容区
        self.stack = QStackedWidget()
        self.stack.setObjectName("contentArea")

        root.addWidget(sidebar)
        root.addWidget(self.stack, 1)

    def _build_sidebar(self):
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # 标题区
        title = QLabel("麒麟运维工具")
        title.setObjectName("appTitle")
        subtitle = QLabel("系统问题修复助手")
        subtitle.setObjectName("appSubTitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        # 导航按钮组（互斥）
        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)

        for index, (key, name) in enumerate(NAV_ITEMS):
            # 「首页」单独一组，其余 8 模块为另一组，中间加分组标题
            if index == 1:
                section = QLabel("功能模块")
                section.setObjectName("navSection")
                layout.addWidget(section)

            btn = QPushButton(name)
            btn.setObjectName("navBtn")
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda checked=False, k=key: self.show_page(k))
            self.nav_group.addButton(btn)
            self._nav_buttons[key] = btn
            layout.addWidget(btn)

        layout.addStretch(1)

        # 底部版本信息
        ver = QLabel("v1.0.0")
        ver.setObjectName("appSubTitle")
        ver.setAlignment(Qt.AlignCenter)
        layout.addWidget(ver)

        return sidebar

    # ------------------------------------------------------------------
    # 页面注册与切换
    # ------------------------------------------------------------------

    def register_page(self, key, page):
        """注册一个页面到内容区，并加入 QStackedWidget。

        key 须与 NAV_ITEMS 中的标识一致。
        """
        self._pages[key] = page
        self.stack.addWidget(page)

    def show_page(self, key):
        """切换内容区页面（公开方法，供首页快捷入口等调用）。

        会同步更新侧边栏按钮的选中状态。
        """
        page = self._pages.get(key)
        if page is None:
            return
        self.stack.setCurrentWidget(page)

        # 同步导航按钮选中态
        for k, btn in self._nav_buttons.items():
            btn.setChecked(k == key)

    def show_home(self):
        """页面注册完成后，切回首页（默认首页）。"""
        self.show_page("home")
