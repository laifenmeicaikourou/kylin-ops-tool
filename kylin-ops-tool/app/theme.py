# -*- coding: utf-8 -*-
"""麒麟运维工具 - 主题样式定义。

统一管理全局颜色与 QSS 样式表，视觉基调为「通用浅色灰蓝」。
所有界面样式均从此处读取，便于后续统一调整。

注意：本文件须兼容 Python 3.8。
"""

# ---------------------------------------------------------------------------
# 颜色常量（浅色灰蓝主题）
# ---------------------------------------------------------------------------

# 主色与背景
COLOR_PRIMARY = "#3B6EA5"        # 主蓝（按钮、高亮）
COLOR_PRIMARY_DARK = "#2E5685"   # 主蓝按下态
COLOR_BG = "#F5F7FA"             # 窗口背景（浅灰蓝）
COLOR_SIDEBAR_BG = "#EDF1F6"     # 侧边栏背景
COLOR_SIDEBAR_HOVER = "#DCE4EE"  # 侧边栏悬停
COLOR_SIDEBAR_ACTIVE = "#C9D8E8" # 侧边栏选中
COLOR_CARD_BG = "#FFFFFF"        # 卡片背景
COLOR_BORDER = "#D8DEE7"         # 边框

# 文字
COLOR_TEXT = "#2A2F36"           # 主文字
COLOR_TEXT_SUB = "#6B7280"       # 次要文字
COLOR_TEXT_LIGHT = "#9AA3AF"     # 弱化文字

# 语义色（用于模块色块 / 状态）
COLOR_BLUE = "#3B6EA5"           # 系统体检 / 网络
COLOR_GREEN = "#2E9E6B"          # 软件包 / 日志
COLOR_ORANGE = "#E08A3C"         # 授权 / 清理 / 瘦身
COLOR_RED = "#D4574F"            # 更新 / 危险
COLOR_SUCCESS = "#2E9E6B"
COLOR_WARNING = "#E0A13C"
COLOR_DANGER = "#D4574F"

# ---------------------------------------------------------------------------
# QSS 样式表
# ---------------------------------------------------------------------------

GLOBAL_QSS = """
/* 全局 */
QWidget {
    background-color: %(bg)s;
    color: %(text)s;
    font-family: "Noto Sans CJK SC", "WenQuanYi Micro Hei", "Microsoft YaHei", sans-serif;
    font-size: 14px;
}

/* 主窗口 */
QMainWindow {
    background-color: %(bg)s;
}

/* 侧边栏 */
#sidebar {
    background-color: %(sidebar_bg)s;
    border-right: 1px solid %(border)s;
}

#appTitle {
    font-size: 18px;
    font-weight: bold;
    color: %(primary)s;
    padding: 16px 12px;
}

#appSubTitle {
    font-size: 11px;
    color: %(text_sub)s;
    padding: 0 12px 12px 12px;
}

/* 侧边栏导航按钮 */
QPushButton#navBtn {
    text-align: left;
    padding: 10px 16px;
    border: none;
    border-radius: 6px;
    background: transparent;
    color: %(text)s;
    font-size: 14px;
}
QPushButton#navBtn:hover {
    background-color: %(sidebar_hover)s;
}
QPushButton#navBtn:checked {
    background-color: %(sidebar_active)s;
    color: %(primary_dark)s;
    font-weight: bold;
}

/* 内容区 */
#contentArea {
    background-color: %(bg)s;
}

/* 卡片 */
#card {
    background-color: %(card_bg)s;
    border: 1px solid %(border)s;
    border-radius: 8px;
}

/* 首页大标题 */
#pageTitle {
    font-size: 22px;
    font-weight: bold;
    color: %(text)s;
}
#pageSubTitle {
    font-size: 13px;
    color: %(text_sub)s;
}

/* 一键体检大按钮 */
QPushButton#scanBtn {
    background-color: %(primary)s;
    color: white;
    font-size: 18px;
    font-weight: bold;
    border: none;
    border-radius: 10px;
    padding: 18px;
}
QPushButton#scanBtn:hover {
    background-color: %(primary_dark)s;
}
QPushButton#scanBtn:pressed {
    background-color: %(primary_dark)s;
}

/* 指标卡数值 */
#metricValue {
    font-size: 24px;
    font-weight: bold;
    color: %(primary)s;
}
#metricLabel {
    font-size: 12px;
    color: %(text_sub)s;
}

/* 通用按钮 */
QPushButton#commonBtn {
    background-color: %(card_bg)s;
    border: 1px solid %(border)s;
    border-radius: 6px;
    padding: 8px 16px;
    color: %(text)s;
}
QPushButton#commonBtn:hover {
    border-color: %(primary)s;
    color: %(primary)s;
}

/* 占位提示 */
#placeholder {
    color: %(text_light)s;
    font-size: 15px;
}
""" % {
    "bg": COLOR_BG,
    "text": COLOR_TEXT,
    "text_sub": COLOR_TEXT_SUB,
    "text_light": COLOR_TEXT_LIGHT,
    "primary": COLOR_PRIMARY,
    "primary_dark": COLOR_PRIMARY_DARK,
    "sidebar_bg": COLOR_SIDEBAR_BG,
    "sidebar_hover": COLOR_SIDEBAR_HOVER,
    "sidebar_active": COLOR_SIDEBAR_ACTIVE,
    "card_bg": COLOR_CARD_BG,
    "border": COLOR_BORDER,
}


def apply_theme(app):
    """将全局样式应用到 QApplication。"""
    app.setStyleSheet(GLOBAL_QSS)
