#!/bin/bash
# 麒麟运维工具 - x86_64 打包脚本
# 用途：一键完成「PyInstaller 打包 → 搭建 deb 结构 → 构建 deb 包」
#
# 用法：
#   bash build/build_x86.sh            # 使用 VERSION 文件中的版本号，打包后自动 patch+1
#   bash build/build_x86.sh 1.2.0      # 手动指定版本号（不自动递增）
#
# 前置：.venv38 虚拟环境已就绪（Python 3.8.10 + PySide6 6.2.4 + PyInstaller 6.15.0）
# 输出：dist/kylin-ops-tool_<版本>_amd64.deb

set -e

# 路径定义
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
SRC_DIR="$ROOT_DIR/kylin-ops-tool"
VENV_PY="$ROOT_DIR/.venv38/bin/python"
ARCH="amd64"
PKG_NAME="kylin-ops-tool"

# 版本号：优先用命令行参数，否则读 VERSION 文件
MANUAL_VERSION=""
if [ -n "$1" ]; then
    VERSION="$1"
    MANUAL_VERSION="1"
else
    VERSION="$(cat "$ROOT_DIR/VERSION" | tr -d '[:space:]')"
fi
echo "本次打包版本：$VERSION"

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
# 复制 control（动态替换版本号）
sed "s/^Version:.*/Version: $VERSION/" debian/control > debian/package-root/DEBIAN/control
# 复制 postinst（桌面快捷方式）
cp debian/postinst debian/package-root/DEBIAN/postinst

# 设置权限
chmod 755 debian/package-root/DEBIAN
chmod 644 debian/package-root/DEBIAN/control
chmod 755 debian/package-root/DEBIAN/postinst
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

# 版本号自动递增（仅当未手动指定时）
if [ -z "$MANUAL_VERSION" ]; then
    NEW_VERSION="$(echo "$VERSION" | awk -F. '{printf "%s.%s.%d", $1, $2, $3+1}')"
    echo "$NEW_VERSION" > "$ROOT_DIR/VERSION"
    echo "版本号已更新：$VERSION -> $NEW_VERSION"
fi
