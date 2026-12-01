#!/bin/bash
# 麒麟运维工具 - x86_64 打包脚本
# 用途：一键完成「PyInstaller 打包 → 搭建 deb 结构 → 构建 deb 包」
#
# 用法：在项目根目录执行  bash build/build_x86.sh
#
# 前置：.venv38 虚拟环境已就绪（Python 3.8.10 + PySide6 6.2.4 + PyInstaller 6.15.0）
# 输出：dist/kylin-ops-tool_1.0.0_amd64.deb

set -e

# 路径定义
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
SRC_DIR="$ROOT_DIR/kylin-ops-tool"
VENV_PY="$ROOT_DIR/.venv38/bin/python"
VERSION="1.0.0"
ARCH="amd64"
PKG_NAME="kylin-ops-tool"

echo "=== 1/4 清理旧打包产物 ==="
rm -rf "$SRC_DIR/build/$PKG_NAME" "$SRC_DIR/dist/$PKG_NAME"
rm -rf "$ROOT_DIR/debian/package-root"

echo "=== 2/4 PyInstaller 打包 ==="
cd "$SRC_DIR"
"$VENV_PY" -m PyInstaller \
    --name "$PKG_NAME" \
    --windowed \
    --onedir \
    --icon assets/kylin-ops-tool.png \
    --noconfirm \
    main.py

echo "=== 3/4 搭建 deb 目录结构 ==="
cd "$ROOT_DIR"
mkdir -p "debian/package-root/opt/$PKG_NAME"
mkdir -p debian/package-root/usr/share/applications
mkdir -p debian/package-root/usr/share/icons/hicolor/256x256/apps
mkdir -p debian/package-root/DEBIAN

# 复制打包产物
cp -r "$SRC_DIR/dist/$PKG_NAME/"* "debian/package-root/opt/$PKG_NAME/"
# 复制图标
cp "$SRC_DIR/assets/kylin-ops-tool.png" "debian/package-root/opt/$PKG_NAME/kylin-ops-tool.png"
cp "$SRC_DIR/assets/kylin-ops-tool.png" "debian/package-root/usr/share/icons/hicolor/256x256/apps/kylin-ops-tool.png"
# 复制 .desktop
cp debian/kylin-ops-tool.desktop debian/package-root/usr/share/applications/kylin-ops-tool.desktop
# 复制 control
cp debian/control debian/package-root/DEBIAN/control

# 设置权限
chmod 755 debian/package-root/DEBIAN
chmod 644 debian/package-root/DEBIAN/control
find debian/package-root/opt debian/package-root/usr -type d -exec chmod 755 {} +
find debian/package-root/opt debian/package-root/usr -type f -exec chmod 644 {} +
chmod 755 "debian/package-root/opt/$PKG_NAME/$PKG_NAME"

echo "=== 4/4 构建 deb 包 ==="
mkdir -p "$ROOT_DIR/dist"
dpkg-deb --build --root-owner-group debian/package-root \
    "$ROOT_DIR/dist/${PKG_NAME}_${VERSION}_${ARCH}.deb"

echo ""
echo "=== 打包完成 ==="
ls -lh "$ROOT_DIR/dist/${PKG_NAME}_${VERSION}_${ARCH}.deb"
