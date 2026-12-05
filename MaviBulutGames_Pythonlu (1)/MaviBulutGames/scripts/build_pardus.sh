#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m pip install --user --upgrade pip pyinstaller pygame
mkdir -p dist
build_one() {
  local slug="$1" source="$2" display="$3"
  pyinstaller --noconfirm --clean --onefile --windowed --name "$slug" "$source"
  local pkg="build/deb/$slug"
  rm -rf "$pkg"
  mkdir -p "$pkg/DEBIAN" "$pkg/usr/bin" "$pkg/usr/share/applications"
  install -m 755 "dist/$slug" "$pkg/usr/bin/$slug"
  cat > "$pkg/DEBIAN/control" <<EOF
Package: $slug
Version: 1.0.0
Section: games
Priority: optional
Architecture: amd64
Maintainer: Mavi Bulut Games
Description: $display
EOF
  cat > "$pkg/usr/share/applications/$slug.desktop" <<EOF
[Desktop Entry]
Name=$display
Exec=/usr/bin/$slug
Type=Application
Terminal=false
Categories=Game;
EOF
  dpkg-deb --build "$pkg" "dist/${slug}-pardus-amd64.deb"
}
build_one "kiyamet-mesaisi" "games/kiyamet_mesaisi.py" "KIYAMET MESAİSI 3D"
build_one "sinsi-cocuk-3d" "games/sinsi_cocuk_3d.py" "Sinsi Cocuk 3D"
build_one "koy-0317" "games/koy_0317.py" "Koy 03.17"
echo "Paketler dist/ klasorunde."
