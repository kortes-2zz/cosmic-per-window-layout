#!/usr/bin/env bash
set -e

echo "1. Установка системных зависимостей..."
sudo apt update
sudo apt install -y python3-evdev python3-pywayland libwayland-dev wayland-protocols git

echo "2. Генерация протоколов COSMIC Wayland..."
TMP_DIR=$(mktemp -d)
P="https"
D="github.com"
git clone --depth 1 "${P}://${D}/pop-os/cosmic-protocols.git" "$TMP_DIR/cosmic-protocols"

EXT_WS_XML=$(find /usr/share/wayland-protocols -name "*ext-workspace*.xml" | head -n 1)
FTL_XML=$(find /usr/share/wayland-protocols -name "*ext-foreign-toplevel-list*.xml" | head -n 1)
cp "$EXT_WS_XML" "$TMP_DIR/ext-workspace-clean.xml"

python3 -c "
import xml.etree.ElementTree as ET
tree = ET.parse('$TMP_DIR/ext-workspace-clean.xml')
for iface in tree.findall('.//interface[@name=\"ext_workspace_group_handle_v1\"]'):
    for ev in list(iface.findall('event')):
        if ev.attrib.get('name') in ('workspace_enter', 'workspace_leave'):
            iface.remove(ev)
tree.write('$TMP_DIR/ext-workspace-clean.xml')
"

mkdir -p ~/.local/lib/cosmic_protocols
rm -rf ~/.local/lib/cosmic_protocols/*
python3 -m pywayland.scanner \
    -i /usr/share/wayland/wayland.xml \
    "$FTL_XML" \
    "$TMP_DIR/ext-workspace-clean.xml" \
    "$TMP_DIR/cosmic-protocols/unstable/cosmic-workspace-unstable-v1.xml" \
    "$TMP_DIR/cosmic-protocols/unstable/cosmic-toplevel-info-unstable-v1.xml" \
    -o ~/.local/lib/cosmic_protocols

rm -rf "$TMP_DIR"

echo "3. Установка скрипта и настройка прав..."
mkdir -p ~/.local/bin
cp cosmic-per-window-layout.py ~/.local/bin/
chmod +x ~/.local/bin/cosmic-per-window-layout.py
sudo usermod -aG input "$USER"

echo "4. Настройка автозапуска systemd..."
mkdir -p ~/.config/systemd/user
cat << 'UNIT' > ~/.config/systemd/user/cosmic-per-window-layout.service
[Unit]
Description=COSMIC Per-Window Keyboard Layout Switcher
After=graphical-session.target

[Service]
ExecStart=/usr/bin/python3 %h/.local/bin/cosmic-per-window-layout.py
Restart=always
RestartSec=3

[Install]
WantedBy=default.target
UNIT

systemctl --user daemon-reload
systemctl --user enable cosmic-per-window-layout.service

echo "Готово! Перезагрузите компьютер (или перезайдите в сессию), чтобы применились права группы input."
