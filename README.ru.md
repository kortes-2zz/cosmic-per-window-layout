[English](README.md) | **Русский**

# COSMIC Per-Window Keyboard Layout Switcher

Лёгкий фоновый демон для среды рабочего стола **COSMIC DE (Pop!_OS 24.04)**, который реализует независимую раскладку клавиатуры для каждого окна (как в Windows или GNOME).

## Как это работает
1. Перехватывает нажатия `Ctrl + Shift` на уровне устройств ввода (`evdev`).
2. Отслеживает активное окно через протокол Wayland `zcosmic_toplevel_info_v1` (`pywayland`).
3. Запоминает выбранный язык (`us` / `ru`) для каждого окна и мгновенно обновляет порядок раскладок в `~/.config/cosmic/com.system76.CosmicComp/v1/xkb_config`, сохраняя работу штатного индикатора на панели COSMIC.

## Установка (Pop!_OS 24.04)

```bash
git clone https://github.com/kortes-2zz/cosmic-per-window-layout.git
cd cosmic-per-window-layout
./install.sh
```

После установки **перезагрузите систему**, чтобы применились права группы `input`.

## Управление службой
* Проверить статус: `systemctl --user status cosmic-per-window-layout.service`
* Остановить: `systemctl --user stop cosmic-per-window-layout.service`
* Отключить автозапуск: `systemctl --user disable cosmic-per-window-layout.service`
