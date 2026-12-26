#!/usr/bin/env bash
# IT TEAM AI - Linux kurulum yardimcisi
# Masaustune ve menuye IT TEAM AI kisayolunu ekler.

DIR="$(cd "$(dirname "$0")" && pwd)"
APP="$DIR/IT-TEAM-AI-x86_64.AppImage"
RUNNER="$DIR/baslat.sh"
ICON="$DIR/icon.png"

if [ ! -f "$APP" ] || [ ! -f "$RUNNER" ] || [ ! -f "$ICON" ]; then
    echo "HATA: Gerekli dosyalar eksik. IT-TEAM-AI-x86_64.AppImage, baslat.sh ve icon.png ayni klasorde olmali."
    read -p "Kapatmak icin Enter'a basin..." _
    exit 1
fi

chmod +x "$APP" "$RUNNER"

ICONS_DIR="$HOME/.local/share/icons"
APPS_DIR="$HOME/.local/share/applications"
mkdir -p "$ICONS_DIR" "$APPS_DIR"

cp "$ICON" "$ICONS_DIR/IT-TEAM-AI.png"

cat > "$APPS_DIR/IT-TEAM-AI.desktop" << DESK
[Desktop Entry]
Name=IT TEAM AI
Comment=MEB uyumlu ogrenme asistani
Exec="$RUNNER"
Icon=$ICONS_DIR/IT-TEAM-AI.png
Terminal=false
Type=Application
Categories=Education;
StartupNotify=true
DESK

chmod +x "$APPS_DIR/IT-TEAM-AI.desktop"

DESKTOP_DIR="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"
if [ -d "$DESKTOP_DIR" ]; then
    cp "$APPS_DIR/IT-TEAM-AI.desktop" "$DESKTOP_DIR/IT-TEAM-AI.desktop"
    chmod +x "$DESKTOP_DIR/IT-TEAM-AI.desktop"
    gio set "$DESKTOP_DIR/IT-TEAM-AI.desktop" metadata::trusted true 2>/dev/null || true
fi

update-desktop-database "$APPS_DIR" 2>/dev/null || true

echo "IT TEAM AI kuruldu."
echo "Uygulama menusunde ve masaustunde IT TEAM AI simgesi olusturuldu."
read -p "Kapatmak icin Enter'a basin..." _
