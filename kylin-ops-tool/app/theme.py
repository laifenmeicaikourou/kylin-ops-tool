# -*- coding: utf-8 -*-
"""麒麟运维工具 - 主题样式定义。

统一管理全局颜色与 QSS 样式表，视觉基调为「通用浅色灰蓝」。
所有界面样式均从此处读取，便于后续统一调整。

设计原则：简洁、美观、专业。层级清晰，状态反馈明确。
注意：本文件须兼容 Python 3.8。
"""

# ---------------------------------------------------------------------------
# 颜色常量（浅色灰蓝主题）
# ---------------------------------------------------------------------------

# 主色与背景
COLOR_PRIMARY = "#4A7DBD"        # 主蓝（按钮、高亮）
COLOR_PRIMARY_DARK = "#3A6599"   # 主蓝按下态
COLOR_PRIMARY_LIGHT = "#E8F0FA"  # 主蓝浅底（选中/高亮背景）
COLOR_BG = "#F5F7FA"             # 窗口背景（浅灰蓝）
COLOR_SIDEBAR_BG = "#EEF2F7"     # 侧边栏背景
COLOR_SIDEBAR_HOVER = "#E2E9F2"  # 侧边栏悬停
COLOR_SIDEBAR_ACTIVE = "#D9E4F0" # 侧边栏选中
COLOR_CARD_BG = "#FFFFFF"        # 卡片背景
COLOR_BORDER = "#E3E8EF"         # 边框
COLOR_BORDER_DARK = "#CDD6E0"    # 深一档边框

# 文字
COLOR_TEXT = "#1F2937"           # 主文字
COLOR_TEXT_SUB = "#6B7280"       # 次要文字
COLOR_TEXT_LIGHT = "#9CA3AF"     # 弱化文字

# 语义色（模块色块 / 状态）
COLOR_BLUE = "#4A7DBD"           # 系统体检 / 网络
COLOR_GREEN = "#2E9E6B"          # 软件包 / 日志
COLOR_ORANGE = "#E08A3C"         # 授权 / 清理 / 瘦身
COLOR_RED = "#D4574F"            # 更新 / 危险
COLOR_SUCCESS = "#2E9E6B"
COLOR_SUCCESS_BG = "#E6F5EE"
COLOR_WARNING = "#E0A13C"
COLOR_WARNING_BG = "#FCF3E3"
COLOR_DANGER = "#D4574F"
COLOR_DANGER_BG = "#FBE9E8"

# ---------------------------------------------------------------------------
# QSS 样式表
# ---------------------------------------------------------------------------

GLOBAL_QSS = """
/* ============ 全局 ============ */
QWidget {
    background-color: %(bg)s;
    color: %(text)s;
    font-family: "Noto Sans CJK SC", "WenQuanYi Micro Hei", "Microsoft YaHei", sans-serif;
    font-size: 14px;
}
QMainWindow, QDialog {
    background-color: %(bg)s;
}

/* 滚动区透明，避免白块 */
QScrollArea {
    background: transparent;
    border: none;
}
QScrollArea > QWidget > QWidget {
    background: transparent;
}

/* 通用滚动条 */
QScrollBar:vertical {
    background: transparent;
    width: 8px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #C4CFDC;
    border-radius: 4px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background: #AEBBCB;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
QScrollBar:horizontal {
    background: transparent;
    height: 8px;
}
QScrollBar::handle:horizontal {
    background: #C4CFDC;
    border-radius: 4px;
    min-width: 30px;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
}

/* ============ 侧边栏 ============ */
#sidebar {
    background-color: %(sidebar_bg)s;
    border-right: 1px solid %(border)s;
}
#appTitle {
    font-size: 17px;
    font-weight: bold;
    color: %(primary_dark)s;
    padding: 22px 20px 2px 20px;
}
#appSubTitle {
    font-size: 11px;
    color: %(text_light)s;
    padding: 2px 20px 16px 20px;
}
#navSection {
    font-size: 11px;
    color: %(text_light)s;
    padding: 8px 20px 4px 20px;
}

QPushButton#navBtn {
    text-align: left;
    padding: 9px 18px;
    margin: 1px 10px;
    border: none;
    border-left: 3px solid transparent;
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
    border-left: 3px solid %(primary)s;
    color: %(primary_dark)s;
    font-weight: bold;
}

/* ============ 内容区 ============ */
#contentArea {
    background-color: %(bg)s;
}

/* ============ 页面标题 ============ */
#pageTitle {
    font-size: 22px;
    font-weight: bold;
    color: %(text)s;
}
#pageSubTitle {
    font-size: 13px;
    color: %(text_sub)s;
}
#sectionTitle {
    font-size: 15px;
    font-weight: bold;
    color: %(text)s;
}

/* ============ 卡片 ============ */
#card {
    background-color: %(card_bg)s;
    border: 1px solid %(border)s;
    border-radius: 10px;
}

/* ============ 按钮 ============ */
/* 主按钮（实心蓝） */
QPushButton#primaryBtn {
    background-color: %(primary)s;
    color: white;
    font-weight: bold;
    border: none;
    border-radius: 8px;
    padding: 10px 22px;
    font-size: 14px;
}
QPushButton#primaryBtn:hover {
    background-color: %(primary_dark)s;
}
QPushButton#primaryBtn:pressed {
    background-color: %(primary_dark)s;
}
QPushButton#primaryBtn:disabled {
    background-color: #C4CFDC;
    color: #F0F3F7;
}

/* 次按钮（描边） */
QPushButton#commonBtn {
    background-color: %(card_bg)s;
    border: 1px solid %(border_dark)s;
    border-radius: 8px;
    padding: 9px 18px;
    color: %(text)s;
    font-size: 13px;
}
QPushButton#commonBtn:hover {
    border-color: %(primary)s;
    color: %(primary_dark)s;
    background-color: %(primary_light)s;
}
QPushButton#commonBtn:pressed {
    background-color: %(sidebar_active)s;
}
QPushButton#commonBtn:disabled {
    color: %(text_light)s;
    border-color: %(border)s;
    background-color: %(bg)s;
}

/* 危险按钮 */
QPushButton#dangerBtn {
    background-color: %(danger)s;
    color: white;
    font-weight: bold;
    border: none;
    border-radius: 8px;
    padding: 9px 18px;
}
QPushButton#dangerBtn:hover {
    background-color: #B8433D;
}
QPushButton#dangerBtn:disabled {
    background-color: #E3A6A2;
}

/* ============ 首页：一键体检大按钮 ============ */
QPushButton#scanBtn {
    background-color: %(primary)s;
    color: white;
    font-size: 18px;
    font-weight: bold;
    border: none;
    border-radius: 12px;
    padding: 20px;
}
QPushButton#scanBtn:hover {
    background-color: %(primary_dark)s;
}
QPushButton#scanBtn:pressed {
    background-color: %(primary_dark)s;
}

/* ============ 首页：常用工具入口（卡片式按钮） ============ */
QPushButton#toolBtn {
    background-color: %(card_bg)s;
    border: 1px solid %(border)s;
    border-radius: 10px;
    padding: 18px 12px;
    font-size: 14px;
    font-weight: bold;
    color: %(text)s;
}
QPushButton#toolBtn:hover {
    border-color: %(primary)s;
    background-color: %(primary_light)s;
}
QPushButton#toolBtn:pressed {
    background-color: %(sidebar_active)s;
}

/* ============ 指标卡 ============ */
#metricValue {
    font-size: 26px;
    font-weight: bold;
    color: %(primary_dark)s;
}
#metricLabel {
    font-size: 12px;
    color: %(text_sub)s;
}
#kvValue {
    font-size: 14px;
    color: %(text)s;
}

/* ============ 状态标签 ============ */
#statusGood {
    color: %(success)s;
    font-weight: bold;
}
#statusWarn {
    color: %(warning)s;
    font-weight: bold;
}
#statusBad {
    color: %(danger)s;
    font-weight: bold;
}

/* ============ 表格 ============ */
QTableWidget {
    background-color: %(card_bg)s;
    border: 1px solid %(border)s;
    border-radius: 8px;
    gridline-color: %(border)s;
    alternate-background-color: #FAFBFD;
    selection-background-color: %(primary_light)s;
    selection-color: %(text)s;
}
QTableWidget::item {
    padding: 6px 8px;
    border: none;
}
QHeaderView::section {
    background-color: #F0F4F9;
    color: %(text_sub)s;
    font-weight: bold;
    font-size: 12px;
    padding: 8px;
    border: none;
    border-bottom: 1px solid %(border)s;
    border-right: 1px solid %(border)s;
    text-align: left;
}
QTableCornerButton::section {
    background-color: #F0F4F9;
    border: none;
    border-bottom: 1px solid %(border)s;
}

/* ============ 标签页 ============ */
QTabWidget::pane {
    border: 1px solid %(border)s;
    border-radius: 8px;
    background-color: %(card_bg)s;
    top: -1px;
}
QTabBar::tab {
    background: transparent;
    color: %(text_sub)s;
    padding: 9px 20px;
    margin-right: 4px;
    border: none;
    border-bottom: 2px solid transparent;
    font-size: 13px;
}
QTabBar::tab:hover {
    color: %(primary_dark)s;
}
QTabBar::tab:selected {
    color: %(primary_dark)s;
    font-weight: bold;
    border-bottom: 2px solid %(primary)s;
}

/* ============ 文本框 ============ */
QTextEdit {
    background-color: %(card_bg)s;
    border: 1px solid %(border)s;
    border-radius: 8px;
    padding: 8px;
    color: %(text)s;
    font-family: "Noto Sans Mono CJK SC", "DejaVu Sans Mono", monospace;
    font-size: 12px;
}

/* ============ 占位提示 ============ */
#placeholder {
    color: %(text_light)s;
    font-size: 15px;
}

/* ============ 提示框 ============ */
#hintText {
    color: %(text_sub)s;
    font-size: 12px;
}
""" % {
    "bg": COLOR_BG,
    "text": COLOR_TEXT,
    "text_sub": COLOR_TEXT_SUB,
    "text_light": COLOR_TEXT_LIGHT,
    "primary": COLOR_PRIMARY,
    "primary_dark": COLOR_PRIMARY_DARK,
    "primary_light": COLOR_PRIMARY_LIGHT,
    "sidebar_bg": COLOR_SIDEBAR_BG,
    "sidebar_hover": COLOR_SIDEBAR_HOVER,
    "sidebar_active": COLOR_SIDEBAR_ACTIVE,
    "card_bg": COLOR_CARD_BG,
    "border": COLOR_BORDER,
    "border_dark": COLOR_BORDER_DARK,
    "success": COLOR_SUCCESS,
    "warning": COLOR_WARNING,
    "danger": COLOR_DANGER,
}


def apply_theme(app):
    """将全局样式应用到 QApplication。"""
    app.setStyleSheet(GLOBAL_QSS)
